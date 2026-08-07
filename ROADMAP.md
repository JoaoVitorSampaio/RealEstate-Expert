# Roadmap

> High-level trajectory: the v1 demo, then future work. Day-to-day work is issue-driven on GitHub; the release/branching rules are in [`project/branching-and-releases.md`](project/branching-and-releases.md).

## v1 — the graded demo (delivered)

Twelve implementation phases across eight weeks, delivered as milestones M1–M12 (the GitHub milestones of the same numbers).

```mermaid
timeline
    title Road to v1.0-demo
    Week 1 : M1 Understanding : M2 Skeleton & tooling
    Week 2 : M3 KG schema : M4 Docker
    Week 3 : M5 Data & ingestion
    Week 4 : M6 Ports & adapters
    Week 5 : M7 GraphRAG pipeline
    Week 6 : M8 Document RAG : M9 Agent (start)
    Week 7 : M9 Agent (finish) : M10 FastAPI
    Week 8 : M11 Streamlit UI : M12 Tests, CI, README, delivery
```

**Definition of v1 done** (Doc 12 §6): a clean clone runs `make demo` and answers all seven demo questions live, grounded and explained, with the anti-hallucination guarantee holding on the adversarial cases — tagged `v1.0-demo`.

## Current status

- **All twelve implementation phases shipped** (M1–M12): Knowledge Graph, ingestion, ports/adapters, GraphRAG, Document RAG, the LangGraph agent, FastAPI, the Streamlit UI, tests and CI. `make demo` runs the system end-to-end.
- **Academic delivery complete:** the SBC article ([`docs/relatorio/`](docs/relatorio/)) and the defense deck ([`docs/apresentacao/`](docs/apresentacao/)).
- **Now:** work is issue-driven — no phase plan is in force. The per-phase scope specs (`prompts/phaseNN.json`) and the bootstrap planning set (backlog, epics, issues, milestones, sprints) were retired once their phases shipped; both remain in the git history.

## Future work (post-v1, out of scope now)

Ordered by how ready the architecture already is for each:

1. **ML price-estimation integration** — the most-prepared extension. Plugs in as a third `EvidenceSource` (`PriceModelSource`), consuming the external ML API, feeding the context builder — no core refactor ([ADR-005](docs/adr/ADR-005-evidence-source-seam.md), Doc 00 §6.4). The `USES_FEATURE`/`EXPLAINED_BY` graph relationships are already declared (Doc 01 §4.6).
2. **Graph migrations** — versioned `graph/migrations/*.cypher` for evolving a populated graph post-release ([ADR-007](docs/adr/ADR-007-graph-migrations.md), currently *Proposed* — needs acceptance).
3. **Multi-agent specialization** — the LangGraph state graph could host specialized agents (e.g., a dedicated investment-comparison agent) as new nodes/edges. Structurally ready, deliberately unbuilt ([`docs/handbook/AI_ENGINEERING.md`](docs/handbook/AI_ENGINEERING.md) §11).
4. **MCP exposure** — `AskService` could be fronted by an MCP server adapter, analogous to the FastAPI adapter. Structurally ready, unbuilt (same reference).
5. **Scale-out** — client/server ChromaDB, conversational memory, authentication/multi-tenancy — all explicitly out of v1 scope (Doc 00 §4.2); revisit only with real need.

Every future item enters via a Proposed ADR before implementation — none is a silent addition.
