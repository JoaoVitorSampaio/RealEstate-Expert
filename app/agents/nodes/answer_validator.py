"""Answer validator node for the Expert Agent (Doc 08 §4-5).

Executes five validation checks, enforces downgrade-only confidence rubric,
and handles single corrective retry loop or safe degradation.
"""

from __future__ import annotations

import re
from typing import Literal

from app.agents.state import ExpertState
from app.models.evidence import GroundedAnswer, Trace


def answer_validator_node(state: ExpertState) -> ExpertState:
    """Validate draft answer against evidence, confidence rubric, and safety rules."""
    graph_ev = state.graph_evidence
    doc_ev = state.doc_evidence

    has_graph = graph_ev is not None and not graph_ev.not_found and bool(graph_ev.entities)
    has_docs = doc_ev is not None and not doc_ev.not_found and bool(doc_ev.chunks)
    has_evidence = has_graph or has_docs

    # Check 1: Parsed answer format
    if state.answer is None:
        return _handle_validation_failure(
            state, "Formato de saída inválido (seções obrigatórias ausentes)."
        )

    ans = state.answer

    # Check 2: Citation validity when evidence exists
    if has_evidence:
        if not ans.entities_used:
            return _handle_validation_failure(
                state, "Nenhuma entidade [E#] foi citada na resposta."
            )
        if not ans.relationships_used and has_graph:
            return _handle_validation_failure(
                state, "Nenhum relacionamento [R#] foi citado na resposta."
            )

        # Check for fabricated E#/R#/D# citations not in context
        merged = state.merged_context or ""
        for tag in ans.entities_used + ans.relationships_used + ans.sources:
            tag_ids = re.findall(r"\[[ERD]\d+\]", tag)
            for tid in tag_ids:
                if tid not in merged:
                    return _handle_validation_failure(
                        state, f"Citação fabricada {tid} não existe no contexto fornecido."
                    )

    # Check 3: Empty evidence rule
    if not has_evidence:
        lower_text = ans.text.lower()
        not_found_kws = ["não encontrei", "nenhum imóvel", "não foi encontrada", "não localizado"]
        if not any(kw in lower_text for kw in not_found_kws):
            return _handle_validation_failure(
                state,
                "Contexto vazio, mas a resposta não conteve declaração de 'não encontrei'.",
            )

    # Check 4: Confidence rubric (downgrade-only)
    expected_conf = _compute_rubric_confidence(state, has_evidence)
    actual_conf = ans.confidence
    final_conf = _downgrade_if_needed(actual_conf, expected_conf)

    # Check 5: Language check (Portuguese heuristic)
    pt_keywords = [" o ", " a ", " de ", " em ", " para ", " não ", " imóvel ", " bairro ", "valor"]
    text_lower = f" {ans.text.lower()} "
    if not any(kw in text_lower for kw in pt_keywords):
        return _handle_validation_failure(state, "A resposta não parece estar em português.")

    # Create validated final answer with downgraded confidence if required
    trace_updated = ans.trace or Trace()
    trace_updated = trace_updated.model_copy(
        update={"confidence": final_conf, "validation_verdict": "PASSED"}
    )

    validated_answer = ans.model_copy(
        update={"confidence": final_conf, "trace": trace_updated}
    )
    state.answer = validated_answer
    return state


def _handle_validation_failure(state: ExpertState, error_reason: str) -> ExpertState:
    state.errors.append(error_reason)

    if state.retry_count < 1:
        state.retry_count += 1
        return state

    # Safe degradation on 2nd failure
    fallback_text = (
        "Não encontrei informações suficientes na base de conhecimento para responder "
        "com precisão à sua pergunta. Por favor, tente ajustar os critérios ou os termos da busca."
    )
    trace_fallback = Trace(confidence="Baixo", validation_verdict="DEGRADED_FALLBACK")
    state.answer = GroundedAnswer(
        text=fallback_text,
        entities_used=[],
        relationships_used=[],
        graph_paths=[],
        confidence="Baixo",
        confidence_reason=f"Degradação segura após falha de validação: {error_reason}",
        sources=[],
        trace=trace_fallback,
    )
    return state


def _compute_rubric_confidence(
    state: ExpertState, has_evidence: bool
) -> Literal["Alto", "Médio", "Baixo"]:
    if not has_evidence:
        return "Baixo"

    graph_ev = state.graph_evidence
    if graph_ev and graph_ev.not_found:
        return "Baixo"

    if state.merged_context and "diverge de" in state.merged_context:
        return "Baixo"

    if graph_ev and len(graph_ev.entities) >= 2 and len(graph_ev.relationships) >= 1:
        return "Alto"

    return "Médio"


def _downgrade_if_needed(
    stated: Literal["Alto", "Médio", "Baixo"], expected: Literal["Alto", "Médio", "Baixo"]
) -> Literal["Alto", "Médio", "Baixo"]:
    order = {"Alto": 3, "Médio": 2, "Baixo": 1}
    stated_val = order.get(stated, 1)
    expected_val = order.get(expected, 1)

    if stated_val > expected_val:
        return expected
    return stated
