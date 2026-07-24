# Document 12 — Deployment & Delivery

> **RealEstate Expert** — Specification, Phase 12
> **Depends on:** Documents 00–11
> **Rule for the agent:** Implemented in Prompt 12 (README, Makefile polish, demo assets — nothing else). This document also defines the academic delivery checklist.

---

## 1. Final deliverables

| Artifact | Requirement satisfied |
|---|---|
| Repository with `make demo` one-command bootstrap | R4 (reproducibility) |
| `README.md` (structure in §2) | R2, R4, R5, R8 |
| `docs/00–12` + ADRs | R2 (explicit schema documented) |
| Seeded Memgraph + Chroma via scripts | R1, R4 |
| Live demo script (§3) | R7 |
| Academic report source material (§4) | course report |

## 2. README structure (professional, English or PT — team choice; PT recommended for grading)

1. Banner + one-paragraph pitch (expert system, KG+GraphRAG+RAG+LLM, João Pessoa).
2. Architecture diagram (from Doc 02) + 5-line explanation.
3. **Quickstart**: prerequisites (Docker, Make), `git clone` → `cp .env.example .env` → add one API key (or Ollama section) → `make demo` → open `localhost:8501`.
4. Configuration table (all `.env` keys, defaults, the embedding-consistency warning — R8).
5. Knowledge Graph section: schema figure (labels + relationships), link to Doc 03, how to open Memgraph Lab (`--profile dev`), 2–3 sample Cypher queries to run manually.
6. Data & sources: summary + link to `data/SOURCES.md` (R5).
7. How it works: GraphRAG pipeline in 8 bullets (Doc 06 §1 figure).
8. Example questions (the 7) with expected behavior.
9. Testing: `make test`, `make test-graph`, coverage badge.
10. Project structure tree; troubleshooting (ports busy, healthcheck timing, missing key, re-index after embedding change); license; team + course credits; future work (ML price-service integration seam, Doc 00 §6.4).

## 3. Live demo script (`docs/demo-roteiro.md`, PT — the R7 artifact)

Timed 10-minute script:

| min | Step | What to show |
|---|---|---|
| 0–1 | `make demo` already up; open UI | title, sidebar, health pills green |
| 1–2 | Open Memgraph Lab | run `MATCH (n) RETURN n LIMIT 100` — the graph exists, visually |
| 2–4 | Question 1 (UFPB + budget) via example button | answer + open **Entidades/Relacionamentos/Caminho** panels; open trace → show the Cypher |
| 4–5 | Question 2 (filhos pequenos) | ranking by security_index; justification cites schools/hospitals |
| 5–6 | Question MCMV | **doc-RAG in action**: sources panel shows `mcmv_regras.md`; explain KG-first conflict rule |
| 6–7 | Select persona **Ana** → profile recommendation | shared bus lines justification — the client-inside-the-graph differentiator |
| 7–8 | Adversarial: "Quais imóveis em Campina Grande?" | honest not-found, confidence Baixo — anti-hallucination live proof |
| 8–9 | Investment A vs B | comparative answer grounded in neighborhood indices |
| 9–10 | Wrap: architecture slide + repo tour (docs/, graph/, tests passing) | reproducibility claim |

Backup plan: pre-recorded GIF/video of the full script committed under `docs/assets/` (network/LLM outage insurance); `LLM_PROVIDER=ollama` documented as offline fallback.

## 4. Academic report checklist (maps report sections → kit sources)

| Report section | Source |
|---|---|
| Introdução + domínio | Doc 00 §1–3 |
| Justificativa da Trilha B | Doc 00 §2 (ADR-001) |
| Modelagem do conhecimento (esquema explícito) | Docs 01, 03 — include the schema tables verbatim (R2) |
| Arquitetura | Doc 02 (+ diagram) |
| Pipeline GraphRAG/RAG | Docs 06, 07 |
| Anti-alucinação e explicabilidade | Doc 08 (contract + validator) |
| Fontes de dados | data/SOURCES.md (R5) |
| Reprodutibilidade | Doc 04 §5, README quickstart (R4) |
| Testes e validação | Doc 11 (coverage map = R3 evidence) |
| Demonstração | §3 script (R7) |
| Trabalhos futuros | ML integration seam (Doc 00 §6.4) |

## 5. Versioning & hygiene

- Conventional Commits; `main` protected by CI; tags `v0.x` per completed phase; final tag `v1.0-demo`.
- `LICENSE` (MIT), `.gitignore` (env, volumes, chroma, caches), `CITATION.cff` optional (CSBC-style referencing).
- Pre-commit hooks: ruff (lint+format), mypy, end-of-file/trailing-whitespace.

## 6. Acceptance criteria (Prompt 12)

1. Fresh-machine test (documented in PR): clone → `make demo` → all 7 questions answered — timed and screenshotted.
2. README renders correctly on GitHub with working links and diagram.
3. `docs/demo-roteiro.md` complete; backup media present.
4. CI green on the release tag.

---

**End of Document 12 — the documentation kit (00–12) is complete. Next artifact set: the 12 phase prompts (`prompts/phaseNN.json`).**
