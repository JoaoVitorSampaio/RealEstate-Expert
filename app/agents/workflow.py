"""LangGraph workflow assembly for ExpertFlow (Doc 02 §3, Doc 08).

Wires all nodes (intent, graph_retriever, doc_retriever, merge_context, generation, validator)
and conditional edges for corrective regeneration loop.
"""

from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from app.agents.intent import IntentDetector
from app.agents.nodes.answer_validator import answer_validator_node
from app.agents.nodes.generation import generation_node
from app.agents.nodes.merge_context import merge_context_node
from app.agents.state import ExpertState
from app.graph.cypher_generator import CypherGenerator
from app.models.evidence import DocChunk, DocEvidence
from app.repositories.ports import DocumentRetriever, GraphRepository, LLMClient


def build_workflow(
    repository: GraphRepository,
    llm_client: LLMClient,
    doc_retriever: DocumentRetriever | None = None,
    row_limit: int = 25,
) -> Any:
    """Build and compile the LangGraph ExpertFlow graph."""
    intent_detector = IntentDetector(llm_client)
    cypher_gen = CypherGenerator(llm_client)

    builder = StateGraph(ExpertState)

    # 1. Intent Node
    def node_intent(state: ExpertState) -> ExpertState:
        intent = intent_detector.detect(state.question)
        state.intent = intent
        return state

    # 2. Graph Retriever Node
    def node_graph(state: ExpertState) -> ExpertState:
        from app.agents.nodes.graph_retriever import GraphRetriever

        retriever = GraphRetriever(repository, cypher_gen, row_limit=row_limit)
        if state.intent:
            evidence = retriever.retrieve(state.question, state.intent)
            state.graph_evidence = evidence
        return state

    # 3. Document Retriever Node
    def node_doc(state: ExpertState) -> ExpertState:
        doc_intents = ("financing", "profile")
        if doc_retriever is not None and state.intent and state.intent.name in doc_intents:
            chunks = doc_retriever.retrieve(state.question, top_k=4)
            doc_chunks = [
                DocChunk(
                    id=f"D{idx}",
                    text=chunk.text,
                    doc_type=str(chunk.metadata.get("doc_type", "general")),
                    source_file=str(chunk.metadata.get("source_file", "")),
                    score=chunk.score,
                )
                for idx, chunk in enumerate(chunks, start=1)
            ]
            state.doc_evidence = DocEvidence(chunks=doc_chunks, not_found=not doc_chunks)
        else:
            state.doc_evidence = DocEvidence(not_found=True)
        return state

    # 4. Merge Context Node
    def node_merge(state: ExpertState) -> ExpertState:
        return merge_context_node(state)

    # 5. Generation Node
    def node_gen(state: ExpertState) -> ExpertState:
        return generation_node(state, llm_client)

    # 6. Answer Validator Node
    def node_val(state: ExpertState) -> ExpertState:
        return answer_validator_node(state)

    # Conditional Routing Edge
    def route_validation(state: ExpertState) -> str:
        if state.answer is None and state.retry_count == 1:
            return "generation"
        return END

    # Add Nodes
    builder.add_node("intent_node", node_intent)
    builder.add_node("graph_retriever", node_graph)
    builder.add_node("doc_retriever", node_doc)
    builder.add_node("merge_context", node_merge)
    builder.add_node("generation", node_gen)
    builder.add_node("answer_validator", node_val)

    # Add Edges
    builder.add_edge(START, "intent_node")
    builder.add_edge("intent_node", "graph_retriever")
    builder.add_edge("graph_retriever", "doc_retriever")
    builder.add_edge("doc_retriever", "merge_context")
    builder.add_edge("merge_context", "generation")
    builder.add_edge("generation", "answer_validator")

    # Conditional Edge
    builder.add_conditional_edges(
        "answer_validator",
        route_validation,
        {"generation": "generation", END: END},
    )

    return builder.compile()
