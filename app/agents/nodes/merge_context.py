"""Context builder node for merging graph and document evidence (Doc 06 §6, Doc 08).

Builds the canonical grounding block with E#/R#/D# IDs, KG-first ordering,
conflict rules, and token pruning.
"""

from __future__ import annotations

from app.agents.state import ExpertState
from app.models.evidence import DocChunk, Entity, Relationship

DEFAULT_TOKEN_BUDGET = 3000


def merge_context_node(
    state: ExpertState, token_budget: int = DEFAULT_TOKEN_BUDGET
) -> ExpertState:
    """Build the merged context block from graph and document evidence."""
    graph_ev = state.graph_evidence
    doc_ev = state.doc_evidence

    has_graph = graph_ev is not None and not graph_ev.not_found and bool(graph_ev.entities)
    has_docs = doc_ev is not None and not doc_ev.not_found and bool(doc_ev.chunks)

    if not has_graph and not has_docs:
        state.merged_context = (
            "CONTEXTO VAZIO (Nenhuma informação foi encontrada no Knowledge Graph "
            "ou nos documentos para esta consulta)."
        )
        return state

    sections: list[str] = []

    if has_graph and graph_ev is not None:
        graph_block = _build_graph_section(
            graph_ev.entities, graph_ev.relationships, graph_ev.paths
        )
        sections.append(graph_block)

    if has_docs and doc_ev is not None:
        doc_block = _build_doc_section(doc_ev.chunks)
        sections.append(doc_block)

    ents = graph_ev.entities if graph_ev else []
    chunks = doc_ev.chunks if doc_ev else []
    conflicts_block = _detect_conflicts(ents, chunks)
    sections.append(f"### CONFLITOS\n{conflicts_block}")

    merged = "\n\n".join(sections)

    if len(merged) / 4 > token_budget:
        merged = _prune_context(merged, token_budget)

    state.merged_context = merged
    return state


def _build_graph_section(
    entities: list[Entity], relationships: list[Relationship], paths: list[list[str]]
) -> str:
    lines = ["### FATOS DO GRAFO (fonte autoritativa)"]

    for idx, ent in enumerate(entities, start=1):
        props_str = ", ".join(f"{k}: {v}" for k, v in ent.properties.items())
        lines.append(f"[E{idx}] {ent.label} {ent.key} — {props_str}")

    key_to_eid = {ent.key: f"E{idx}" for idx, ent in enumerate(entities, start=1)}
    for idx, rel in enumerate(relationships, start=1):
        from_id = key_to_eid.get(rel.from_key, rel.from_key)
        to_id = key_to_eid.get(rel.to_key, rel.to_key)
        props = ", ".join(f"{k}:{v}" for k, v in rel.properties.items())
        props_str = f" {{{props}}}" if rel.properties else ""
        lines.append(f"[R{idx}] ({from_id})-[{rel.type}{props_str}]->({to_id})")

    if paths:
        path_strs = [" → ".join(p) for p in paths]
        lines.append("CAMINHOS: " + " | ".join(path_strs))

    return "\n".join(lines)


def _build_doc_section(chunks: list[DocChunk]) -> str:
    lines = ["### DOCUMENTOS (fonte complementar)"]
    for idx, chunk in enumerate(chunks, start=1):
        source = chunk.source_file or "documento"
        lines.append(f"[D{idx}] {source}: \"{chunk.text.strip()}\" (score {chunk.score:.2f})")
    return "\n".join(lines)


def _detect_conflicts(entities: list[Entity], chunks: list[DocChunk]) -> str:
    conflicts: list[str] = []
    for idx_e, ent in enumerate(entities, start=1):
        for idx_d, chunk in enumerate(chunks, start=1):
            if "price" in ent.properties or "price_rent" in ent.properties:
                p_val = ent.properties.get("price") or ent.properties.get("price_rent")
                if "R$" in chunk.text and str(p_val) not in chunk.text:
                    conflicts.append(
                        f"[E{idx_e}] ({ent.label} {ent.key}) diverge de [D{idx_d}]: "
                        f"prevalece o grafo (preço R$ {p_val})."
                    )
    if not conflicts:
        return "(nenhum)"
    return "\n".join(conflicts)


def _prune_context(text: str, max_tokens: int) -> str:
    max_chars = max_tokens * 4
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n... [conteúdo truncado para limite de orçamento de tokens]"
