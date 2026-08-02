"""Typed errors for the document-RAG pipeline (Doc 07)."""

from __future__ import annotations


class RagError(RuntimeError):
    """Base class for document-RAG failures."""


class IndexNotFoundError(RagError):
    """The Chroma index / manifest does not exist yet (run ``index-docs`` first)."""


class ManifestMismatchError(RagError):
    """The configured embedding model differs from the one used to build the index.

    Querying with a different model than indexing yields meaningless similarities
    (requirement R8), so startup aborts instead of returning silent garbage.
    """
