# Codex Phase Prompts — RealEstate Expert

Usage:
1. Pin `_global.json` (role + global rules) in the agent session.
2. Send `phase01.json` … `phase12.json` **in order**, one per session/PR.
3. The agent must finish each phase with the handoff report defined in `_global.json`.
4. `docs/00–12` are the single source of truth; prompts only scope the work.

Phase map:
01 understanding · 02 skeleton+tooling · 03 cypher schema · 04 docker · 05 data+seed ·
06 ports+repository+LLM adapters · 07 GraphRAG · 08 document RAG · 09 agent+LangGraph ·
10 FastAPI · 11 Streamlit · 12 tests+CI+README+delivery
