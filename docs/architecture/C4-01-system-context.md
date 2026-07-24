# C4 — Level 1: System Context

> The RealEstate Expert System as a single box, and the people and external systems it interacts with. Consistent with Doc 02 and the actor list in `docs/requirements/04-actors-personas.md`. This is the only C4 level that shows the system as opaque; Level 2 (container) and the component-map (Level 3) drill inward.

```mermaid
C4Context
    title System Context — RealEstate Expert System

    Person(user, "End User", "Prospective buyer/renter/investor asking real-estate questions in Portuguese")
    Person(curator, "Data Curator", "Project team member who curates seed data and runs ingestion")
    Person(evaluator, "Course Evaluator", "Professor verifying R1–R8 and running the live demo")

    System(res, "RealEstate Expert System", "Graph-First expert system: answers grounded, explained real-estate questions from a Knowledge Graph + documents; the LLM never originates facts")

    System_Ext(llm, "LLM Provider", "OpenAI | Gemini | Anthropic | Ollama — NLU (intent), fallback Cypher generation, answer synthesis, embeddings")
    System_Ext(ml, "Future ML Price Service", "Not implemented in v1 — future EvidenceSource for price estimation (Doc 00 §6.4)")

    Rel(user, res, "Asks questions, reads grounded answers", "HTTPS (Streamlit UI / POST /ask)")
    Rel(curator, res, "Seeds graph, indexes documents", "make seed / make index-docs / POST /ingest/*")
    Rel(evaluator, res, "Runs the reproducible demo", "make demo, demo-roteiro.md")
    Rel(res, llm, "Sends prompts, receives completions & embeddings", "HTTPS API, provider via .env")
    Rel(res, ml, "Would consume price estimates (future)", "HTTPS — seam only, unimplemented")
```

## Notes

- **Memgraph and ChromaDB are deliberately not shown here** as external systems: per Doc 04 §2.5, Chroma runs embedded in the API process, and Memgraph is an internal container of the system's own deployment — both are *containers* of the system (Level 2), not external actors. Showing them at context level would misrepresent the trust boundary. (The kit's Doc 13 diagram 06 confirms both live inside the `docker compose` boundary.)
- **The LLM Provider is the one genuine external dependency** in the trust boundary sense — it is off-host, reached over HTTPS with a key, and swappable by configuration (NFR-005). The anti-hallucination contract (Doc 08) exists precisely because this external system is powerful but must never be trusted as a source of facts.
- **The Future ML Price Service** is drawn to make the `EvidenceSource` seam (Doc 00 §6.4, ADR-005) visible at the highest level — it is the one planned future context change the architecture is explicitly shaped to absorb without refactoring.
