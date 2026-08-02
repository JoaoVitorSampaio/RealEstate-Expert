"""Orchestration service for Expert Agent query processing (Doc 02 §3, Doc 09).

``AskService`` executes the compiled LangGraph workflow and returns a typed ``GroundedAnswer``.
"""

from __future__ import annotations

import structlog

from app.agents.state import ExpertState
from app.agents.workflow import build_workflow
from app.models.evidence import GroundedAnswer, Trace
from app.repositories.ports import DocumentRetriever, GraphRepository, LLMClient

logger = structlog.get_logger(__name__)


class AskService:
    """High-level orchestration service for answering user questions."""

    def __init__(
        self,
        repository: GraphRepository,
        llm_client: LLMClient,
        doc_retriever: DocumentRetriever | None = None,
        row_limit: int = 25,
    ) -> None:
        """Initialize AskService with ports and build compiled workflow."""
        self._repository = repository
        self._llm_client = llm_client
        self._doc_retriever = doc_retriever
        self._workflow = build_workflow(
            repository=repository,
            llm_client=llm_client,
            doc_retriever=doc_retriever,
            row_limit=row_limit,
        )

    def ask(self, question: str) -> GroundedAnswer:
        """Process a user question through ExpertFlow and return GroundedAnswer."""
        logger.info("ask_service_query_started", question=question)

        initial_state = ExpertState(question=question)
        final_state_dict = self._workflow.invoke(initial_state)

        if isinstance(final_state_dict, dict):
            final_state = ExpertState(**final_state_dict)
        else:
            final_state = final_state_dict

        if final_state.answer is not None:
            logger.info(
                "ask_service_query_completed",
                confidence=final_state.answer.confidence,
                entities_count=len(final_state.answer.entities_used),
            )
            return final_state.answer

        # Default fallback if workflow fails unexpectedly
        fallback_text = (
            "Não foi possível processar sua pergunta. Por favor, tente novamente com "
            "outros termos."
        )
        logger.warn("ask_service_query_fallback", question=question)
        return GroundedAnswer(
            text=fallback_text,
            entities_used=[],
            relationships_used=[],
            graph_paths=[],
            confidence="Baixo",
            confidence_reason="Falha inesperada no processamento do fluxo.",
            sources=[],
            trace=Trace(confidence="Baixo", validation_verdict="FAILED"),
        )
