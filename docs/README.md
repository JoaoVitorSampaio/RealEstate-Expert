# Documentação — índice

Mapa de toda a documentação do **RealEstate Expert**. Comece por aqui quando não
souber onde algo mora.

**Precedência em caso de conflito:** `00`–`12` (menor número vence) → `13` →
`adr/` → `handbook/` e `requirements/`. Discorda de uma spec? Escreva uma ADR
`proposed` e sinalize — nunca reescreva documento aprovado em silêncio (CLAUDE.md).

## Especificação mestre (00–13)

O kit que define o sistema. Ler antes de implementar qualquer coisa na área.

| # | Documento | Assunto |
|---|---|---|
| 00 | [Project Overview](00-project-overview.md) | escopo, dependências permitidas, árvore de diretórios |
| 01 | [Domain Model](01-domain-model.md) | entidades, relacionamentos, linguagem ubíqua |
| 02 | [Architecture](02-architecture.md) | Clean Architecture, DIP, fluxo do `ask` |
| 03 | [Knowledge Graph](03-knowledge-graph.md) | schema Memgraph/Cypher, labels, constraints |
| 04 | [Database & Docker](04-database.md) | infraestrutura, compose, volumes |
| 05 | [Data & Ingestion](05-data-ingestion.md) | CSVs semente, `load.cypher`, `seed_graph()` |
| 06 | [GraphRAG Pipeline](06-graphrag.md) | recuperação no grafo, expansão, ranking |
| 07 | [Document RAG](07-rag.md) | chunking, indexação e retrieval no Chroma |
| 08 | [Expert Agent](08-agent.md) | contrato do agente, rubrica de confiança, system prompt |
| 09 | [API](09-api.md) | endpoints FastAPI, schemas, erros |
| 10 | [Frontend](10-frontend.md) | Streamlit, contrato de UI |
| 11 | [Testing](11-testing.md) | estratégia, suítes críticas de segurança |
| 12 | [Deployment & Delivery](12-deployment.md) | entrega, critérios de v1 pronto |
| 13 | [Diagramas](13-diagrams.md) | diagramas oficiais em Mermaid |

## Decisões de arquitetura (ADRs)

[`adr/`](adr/) — [índice](adr/README.md) · [template](adr/template.md)

| ADR | Decisão |
|---|---|
| [001](adr/ADR-001-trilha-b-property-graph.md) | Trilha B (property graph) em vez de RDF/OWL |
| [002](adr/ADR-002-amenities-as-nodes.md) | Comodidades como nós, não propriedades booleanas |
| [003](adr/ADR-003-template-first-cypher.md) | Cypher template-first, com fallback LLM + validação |
| [004](adr/ADR-004-kg-authoritative-over-documents.md) | KG prevalece sobre documentos em conflito |
| [005](adr/ADR-005-evidence-source-seam.md) | `EvidenceSource` como costura para ML futuro |
| [006](adr/ADR-006-embedded-chroma.md) | ChromaDB embarcado (sem serviço separado no v1) |
| [007](adr/ADR-007-graph-migrations.md) | Migrações de grafo versionadas — **proposed** |
| [008](adr/ADR-008-requirements-docs-in-english.md) | Docs de engenharia em inglês, texto de usuário em pt-BR |
| [009](adr/ADR-009-real-scraped-property-data.md) | Anúncios reais coletados como base de imóveis |

## Visões de arquitetura

[`architecture/`](architecture/) — as visões C4 e a avaliação de padrões.

| Documento | O que mostra |
|---|---|
| [C4-01 System Context](architecture/C4-01-system-context.md) | pessoas e sistemas externos |
| [C4-02 Container](architecture/C4-02-container.md) | API, UI, Memgraph, Chroma |
| [C4-03 Component Map](architecture/C4-03-component-map.md) | componentes dentro da API |
| [Activity — Ask Flow](architecture/activity-ask-flow.md) | o caso de uso `ask` passo a passo |
| [PATTERNS](architecture/PATTERNS.md) | padrões de projeto avaliados contra o kit |

## Handbook de engenharia

[`handbook/`](handbook/) — como escrever código aqui.

| Guia | Quando abrir |
|---|---|
| [SOFTWARE_ENGINEERING](handbook/SOFTWARE_ENGINEERING.md) | princípios aplicados a este código |
| [CODING_STANDARDS](handbook/CODING_STANDARDS.md) | checklist revisável de code review |
| [TESTING_GUIDE](handbook/TESTING_GUIDE.md) | como testar cada camada |
| [GRAPH_MODELING_GUIDE](handbook/GRAPH_MODELING_GUIDE.md) | modelar nós e relacionamentos |
| [GRAPHRAG_GUIDE](handbook/GRAPHRAG_GUIDE.md) | recuperação sobre o grafo |
| [PROMPT_GUIDE](handbook/PROMPT_GUIDE.md) | escrever/versionar prompts em `app/prompts/` |
| [AI_ENGINEERING](handbook/AI_ENGINEERING.md) | decisões de LLM, limites YAGNI |

## Requisitos

[`requirements/`](requirements/) — 01 [metas de negócio](requirements/01-business-goals.md) ·
02 [funcionais](requirements/02-functional-requirements.md) ·
03 [não-funcionais](requirements/03-non-functional-requirements.md) ·
04 [atores/personas](requirements/04-actors-personas.md) ·
05 [user stories](requirements/05-user-stories.md) ·
06 [casos de uso](requirements/06-use-cases.md) ·
07 [matriz de rastreabilidade](requirements/07-traceability-matrix.md) ·
08 [análise de riscos](requirements/08-risk-analysis.md) ·
09 [DoR/DoD](requirements/09-definition-of-ready-done.md)

## Entrega acadêmica

| Onde | O que é |
|---|---|
| [`relatorio/`](relatorio/) | artigo final no template SBC (`artigo.pdf`) |
| [`apresentacao/`](apresentacao/) | slides da defesa (`slides.html`, `slides.pdf`) + [roteiro de falas](apresentacao/roteiro-falas.md) |
| [`demo-roteiro.md`](demo-roteiro.md) | roteiro da demo ao vivo de 10 min (Doc 12 §3) |

## Documentação fora de `docs/`

| Onde | O que é |
|---|---|
| [`../README.md`](../README.md) | visão geral e quickstart |
| [`../ARCHITECTURE.md`](../ARCHITECTURE.md) | porta de entrada da arquitetura (mapa de 2 páginas) |
| [`../ROADMAP.md`](../ROADMAP.md) | status atual e trabalho futuro |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | fluxo de contribuição, commits, branches |
| [`../CHANGELOG.md`](../CHANGELOG.md) | histórico de mudanças |
| [`../CLAUDE.md`](../CLAUDE.md) | regras permanentes para sessões de IA |
| [`../project/branching-and-releases.md`](../project/branching-and-releases.md) | modelo de branches e SemVer |
| [`../data/SOURCES.md`](../data/SOURCES.md) | proveniência dos dados semente |
| [`../data/analytics/README.md`](../data/analytics/README.md) | dataset analítico (fora do núcleo do KG) |

> **Nota histórica.** Docs 00–12 e `requirements/` citam `prompts/phaseNN.json`
> (as specs de escopo por fase) e `project/backlog|sprints.md`. Esses arquivos
> foram removidos quando as 12 fases foram concluídas — leia as citações como
> registro histórico, não como arquivos a abrir. Continuam no histórico do git.
