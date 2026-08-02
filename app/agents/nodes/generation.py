"""Generation node for the Expert Agent (Doc 08 §2).

Performs a single LLM call with temperature <= 0.2 under the canonical System Prompt,
combining the user question and merged context.
"""

from __future__ import annotations

from pathlib import Path

from app.agents.answer_parser import parse_answer
from app.agents.state import ExpertState
from app.models.evidence import Trace
from app.repositories.ports import LLMClient


def load_system_prompt() -> str:
    """Load the canonical system prompt from app/prompts/agent_system.md."""
    prompt_path = Path(__file__).resolve().parents[2] / "prompts" / "agent_system.md"
    if prompt_path.exists():
        content = prompt_path.read_text(encoding="utf-8").strip()
        lines = [line for line in content.splitlines() if not line.startswith("<!--")]
        return "\n".join(lines).strip()
    return (
        "Você é o RealEstate Expert, um sistema especialista em imóveis de João Pessoa-PB.\n"
        "Sua ÚNICA fonte de conhecimento é o CONTEXTO fornecido abaixo.\n"
        "FORMATO DE SAÍDA (obrigatório):\n"
        "Resposta: <texto>\n"
        "Entidades utilizadas: <lista>\n"
        "Relacionamentos utilizados: <lista>\n"
        "Caminho no grafo: <caminho>\n"
        "Nível de confiança: Alto | Médio | Baixo — <justificativa>"
    )


def generation_node(state: ExpertState, llm_client: LLMClient) -> ExpertState:
    """Run generation call with LLMClient and parse output into state.draft_answer."""
    system_prompt = load_system_prompt()
    context = state.merged_context or "CONTEXTO VAZIO"

    user_prompt = f"PERGUNTA DO USUÁRIO: {state.question}\n\nCONTEXTO:\n{context}"

    if state.retry_count > 0 and state.errors:
        err_msg = state.errors[-1]
        user_prompt += (
            f"\n\nATENÇÃO (CORREÇÃO DE FORMATO): Tentativa anterior falhou: {err_msg}.\n"
            "Preencha OBRIGATORIAMENTE todas as seções do FORMATO DE SAÍDA "
            "(Resposta:, Entidades utilizadas:, Relacionamentos utilizados:, "
            "Caminho no grafo:, Nível de confiança:)."
        )

    full_prompt = f"{system_prompt}\n\n{user_prompt}"

    raw_response = llm_client.complete(full_prompt, temperature=0.1, max_tokens=1000)
    state.draft_answer = raw_response

    intent_name = state.intent.name if state.intent else "general_search"
    slots = state.intent.slots if state.intent else {}
    cypher = state.graph_evidence.cypher_executed if state.graph_evidence else ""
    c_params = state.graph_evidence.params if state.graph_evidence else {}
    e_count = len(state.graph_evidence.entities) if state.graph_evidence else 0
    d_count = len(state.doc_evidence.chunks) if state.doc_evidence else 0

    trace = Trace(
        intent_classified=intent_name,
        slots=slots,
        cypher_executed=cypher,
        cypher_params=c_params,
        entities_count=e_count,
        doc_chunks_count=d_count,
    )

    parsed = parse_answer(raw_response, trace=trace)
    if parsed:
        state.answer = parsed

    return state
