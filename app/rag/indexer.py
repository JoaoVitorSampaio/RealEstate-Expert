"""Document indexing pipeline (Doc 07 §2) — parse → chunk → embed → Chroma.

``chromadb`` is imported **only** here and in ``retriever.py`` (architecture rule,
``prompts/phase08.json``). Indexing is **idempotent**: a ``manifest.json`` records
each file's SHA-256 and the embedding model; unchanged files are skipped, and a
change of embedding model forces a full re-index (requirement R8).
"""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import chromadb
from pydantic import BaseModel, ConfigDict, Field

from app.rag.chunking import TextChunk, chunk_markdown
from app.rag.doc_types import doc_type_for, is_known_document
from app.rag.errors import IndexNotFoundError, RagError
from app.repositories.ports import LLMClient
from app.utils.config import Settings
from app.utils.logging import get_logger

logger = get_logger(__name__)

_COLLECTION = "documents"
_MANIFEST = "manifest.json"
_SUPPORTED_SUFFIXES = {".md", ".txt", ".pdf"}


class IndexReport(BaseModel):
    """Summary of an indexing run (Doc 07 §5 idempotency)."""

    model_config = ConfigDict(frozen=True)

    indexed_files: list[str] = Field(default_factory=list)
    skipped_files: list[str] = Field(default_factory=list)
    total_chunks: int = 0
    embedding_model: str = ""
    reindexed_all: bool = False


class DocumentIndexer:
    """Indexes ``data/documents/*`` into a persisted Chroma collection."""

    def __init__(self, settings: Settings, embedder: LLMClient) -> None:
        self._settings = settings
        self._embedder = embedder
        self._chroma_dir = Path(settings.chroma_dir)

    # -- manifest -----------------------------------------------------------
    def _manifest_path(self) -> Path:
        return self._chroma_dir / _MANIFEST

    def _load_manifest(self) -> dict[str, Any]:
        path = self._manifest_path()
        if path.exists():
            data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
            return data
        return {"embedding_model": self._settings.embedding_model, "files": {}}

    def _write_manifest(self, files: dict[str, str]) -> None:
        payload = {"embedding_model": self._settings.embedding_model, "files": files}
        self._manifest_path().write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    # -- parsing / chunking -------------------------------------------------
    def _read_text(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix in {".md", ".txt"}:
            return path.read_text(encoding="utf-8")
        if suffix == ".pdf":
            return self._read_pdf(path)
        raise RagError(f"formato de documento não suportado: {path.name}")

    def _read_pdf(self, path: Path) -> str:
        try:
            from pypdf import PdfReader
        except ImportError as exc:  # seed base is Markdown; PDF support is optional
            raise RagError(
                "suporte a PDF requer o pacote 'pypdf', que não está instalado "
                "(a base seed é Markdown). Adicione 'pypdf' às dependências para indexar PDFs."
            ) from exc
        reader = PdfReader(str(path))
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)

    def _chunks_for(self, path: Path) -> list[TextChunk]:
        return chunk_markdown(
            self._read_text(path),
            chunk_size=self._settings.chunk_size,
            chunk_overlap=self._settings.chunk_overlap,
        )

    def _payload(
        self, filename: str, chunks: list[TextChunk]
    ) -> tuple[list[str], list[str], list[dict[str, Any]]]:
        doc_type = doc_type_for(filename)
        if not is_known_document(filename):
            logger.warning("rag.unknown_doc_type", file=filename, fallback=doc_type)
        indexed_at = datetime.now(UTC).isoformat()
        ids = [hashlib.sha1(f"{filename}:{c.chunk_index}".encode()).hexdigest() for c in chunks]
        documents = [c.text for c in chunks]
        metadatas: list[dict[str, Any]] = [
            {
                "source_file": filename,
                "doc_type": doc_type,
                "section": c.section,
                "chunk_index": c.chunk_index,
                "indexed_at": indexed_at,
                "embedding_model": self._settings.embedding_model,
            }
            for c in chunks
        ]
        return ids, documents, metadatas

    # -- main ---------------------------------------------------------------
    def index(self, documents_dir: Path = Path("data/documents")) -> IndexReport:
        """Index every supported file in ``documents_dir`` (idempotent)."""
        if not documents_dir.is_dir():
            raise IndexNotFoundError(f"diretório de documentos ausente: {documents_dir}")
        self._chroma_dir.mkdir(parents=True, exist_ok=True)

        manifest = self._load_manifest()
        model = self._settings.embedding_model
        known: dict[str, str] = dict(manifest.get("files", {}))
        model_changed = bool(known) and manifest.get("embedding_model") != model

        client = chromadb.PersistentClient(path=str(self._chroma_dir))
        if model_changed:
            logger.warning(
                "rag.reindex_all",
                reason="embedding_model_changed",
                old=manifest.get("embedding_model"),
                new=model,
            )
            try:
                client.delete_collection(_COLLECTION)
            except Exception:  # collection may not exist yet
                logger.info("rag.collection_absent_on_reindex")
            known = {}
        collection = client.get_or_create_collection(
            name=_COLLECTION, metadata={"hnsw:space": "cosine"}
        )

        indexed: list[str] = []
        skipped: list[str] = []
        total_chunks = 0
        files_meta: dict[str, str] = {}

        for path in sorted(documents_dir.iterdir()):
            if not path.is_file() or path.suffix.lower() not in _SUPPORTED_SUFFIXES:
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            files_meta[path.name] = digest
            if known.get(path.name) == digest:
                skipped.append(path.name)
                continue

            collection.delete(where={"source_file": path.name})
            chunks = self._chunks_for(path)
            indexed.append(path.name)
            if not chunks:
                logger.warning("rag.empty_document", file=path.name)
                continue
            ids, documents, metadatas = self._payload(path.name, chunks)
            embeddings = self._embedder.embed(documents)
            collection.upsert(
                ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas
            )
            total_chunks += len(chunks)

        self._write_manifest(files_meta)
        logger.info(
            "rag.index_done",
            indexed=len(indexed),
            skipped=len(skipped),
            chunks=total_chunks,
            reindexed_all=model_changed,
        )
        return IndexReport(
            indexed_files=indexed,
            skipped_files=skipped,
            total_chunks=total_chunks,
            embedding_model=model,
            reindexed_all=model_changed,
        )
