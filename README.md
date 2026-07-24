# RealEstate Expert System

> Sistema Especialista em resposta a perguntas em linguagem natural sobre o mercado imobiliário, construído sobre um **Knowledge Graph** como fonte única da verdade, com **GraphRAG**, **RAG** documental e **LLMs** atuando exclusivamente como camada de compreensão e síntese — nunca como fonte de conhecimento.

[![Status](https://img.shields.io/badge/status-planejamento%20%2F%20arquitetura-blue)]()
[![Licença](https://img.shields.io/badge/licença-a%20definir-lightgrey)]()
[![Arquitetura](https://img.shields.io/badge/arquitetura-Clean%20Architecture-green)]()

---

## 1. O que é este projeto

O **RealEstate Expert System** é um sistema especialista acadêmico — construído com rigor de engenharia de nível profissional — capaz de responder perguntas em linguagem natural sobre imóveis, condomínios, regiões, preços de referência, características e relações do domínio imobiliário.

O sistema **não faz predição de preços via Machine Learning**. Ele responde com base em fatos armazenados em um Knowledge Graph (e, complementarmente, em documentos indexados via RAG). A arquitetura, no entanto, é desenhada para permitir que um futuro serviço de ML de precificação seja integrado via API, sem exigir refatoração estrutural. Veja [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#extensibilidade-para-machine-learning-futuro).

### Princípio central: Graph-First

```
O Knowledge Graph é a fonte primária da verdade.
O LLM nunca é a fonte de conhecimento — apenas entende a pergunta e sintetiza a resposta.
```

Pipeline de raciocínio de alto nível:

```mermaid
flowchart LR
    A[Pergunta do usuário] --> B[Análise de Intenção]
    B --> C[Recuperação no Knowledge Graph]
    C --> D[Expansão de Grafo]
    D --> E[Recuperação de Documentos - opcional]
    E --> F[Context Builder]
    F --> G[LLM]
    G --> H[Resposta Fundamentada]
```

Detalhes completos do pipeline: [`docs/GRAPHRAG_GUIDE.md`](docs/GRAPHRAG_GUIDE.md).

---

## 2. Por que este projeto existe

- Demonstrar, em profundidade, a construção de um sistema especialista **Graph-First** — em contraste com abordagens "RAG ingênuo" que tratam o LLM como fonte de conhecimento.
- Servir como implementação de referência open-source para arquiteturas que combinam **Knowledge Graphs**, **GraphRAG**, **RAG** e **LLMs** com práticas profissionais de engenharia de software (Clean Architecture, DDD, SOLID, Repository Pattern, DI, testabilidade).
- Provar que rigor acadêmico e rigor de engenharia de produção não são mutuamente exclusivos.

Objetivos de negócio detalhados: [`docs/requirements/business-goals.md`](docs/requirements/business-goals.md).

---

## 3. Status do projeto

Este repositório está atualmente na **fase de fundação (Fase 0 — Arquitetura e Planejamento)**. Nenhum código de implementação foi escrito ainda, por decisão deliberada: a base de arquitetura, requisitos, modelagem de grafo, estratégia de GraphRAG e organização de engenharia precisam estar sólidas antes da primeira linha de código.

Acompanhe o progresso em [`docs/ROADMAP.md`](docs/ROADMAP.md) e no board de milestones em [`docs/project-management/milestones.md`](docs/project-management/milestones.md).

---

## 4. Arquitetura em um parágrafo

O sistema segue **Clean Architecture** com camadas de `domain`, `application`, `infrastructure` e `api` isoladas por interfaces (Repository Pattern + Dependency Injection). A camada de `graphrag` orquestra a detecção de intenção, geração e validação de Cypher, expansão de relacionamentos, ranking e construção de contexto. A camada de `rag` complementa com recuperação vetorial de documentos (ChromaDB) quando o grafo não é suficiente. Um orquestrador baseado em **LangGraph** coordena o pipeline como um grafo de estados, preparando o terreno para suporte multi-agente futuro. A API é exposta via **FastAPI**; uma UI de demonstração roda em **Streamlit**. Todo o ambiente é containerizado com **Docker**.

Diagrama completo (C4, sequência, UML): [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) e [`docs/diagrams/`](docs/diagrams/).

Decisões arquiteturais justificadas individualmente: [`docs/adr/`](docs/adr/README.md).

---

## 5. Stack tecnológica (proposta e justificada via ADR)

| Camada | Tecnologia | ADR |
|---|---|---|
| Banco de grafo | Memgraph | [ADR-0002](docs/adr/0002-memgraph-graph-database.md) |
| Orquestração de pipeline | LangGraph | [ADR-0004](docs/adr/0004-langgraph-orchestration.md) |
| API | FastAPI | [ADR-0005](docs/adr/0005-fastapi-api-layer.md) |
| UI de demonstração | Streamlit | [ADR-0006](docs/adr/0006-streamlit-demo-ui.md) |
| Vector store | ChromaDB | [ADR-0007](docs/adr/0007-chromadb-vector-store.md) |
| Empacotamento/execução | Docker / Docker Compose | [ADR-0008](docs/adr/0008-docker-deployment.md) |
| Validação e tipagem | Pydantic v2 | [ADR-0012](docs/adr/0012-pydantic-v2-strong-typing.md) |
| Estilo arquitetural | Clean Architecture + DDD | [ADR-0001](docs/adr/0001-clean-architecture.md) |

---

## 6. Estrutura do repositório

A estrutura completa, com a justificativa de cada pasta, está documentada em [`docs/REPOSITORY_STRUCTURE.md`](docs/REPOSITORY_STRUCTURE.md). Resumo:

```
app/                  # Código de aplicação (Clean Architecture)
├── api/              # Camada de entrada HTTP (FastAPI routers, controllers finos)
├── agents/           # Nós/agentes do grafo LangGraph
├── application/       # Casos de uso (orquestração de domínio, sem lógica de negócio)
├── domain/            # Entidades, value objects, regras de negócio puras
├── infrastructure/     # Implementações concretas (DB, LLM providers, cache)
├── repositories/       # Implementações do Repository Pattern
├── services/           # Serviços de domínio e de aplicação
├── graph/              # Acesso e modelagem do Knowledge Graph
├── graphrag/           # Pipeline GraphRAG (intenção, Cypher, expansão, ranking)
├── rag/                 # Pipeline de RAG documental
├── vectorstore/         # Integração com ChromaDB
├── prompts/             # Templates de prompt versionados
├── schemas/             # Contratos Pydantic (I/O)
├── models/              # Modelos de domínio/DTOs internos
├── config/              # Configuração via variáveis de ambiente (12-Factor)
└── core/                # Cross-cutting concerns (logging, exceptions, DI container)
tests/                  # Testes unitários, integração e e2e
scripts/                # Scripts operacionais (ingestão, seed, migração de grafo)
docker/                 # Artefatos de containerização
docs/                   # Toda a documentação de engenharia
examples/               # Exemplos de uso da API e de perguntas suportadas
.github/                # Templates de issue/PR, CODEOWNERS, CI (futuro)
data/                   # Dados de exemplo/seed (não versionar dados sensíveis)
```

---

## 7. Documentação

| Documento | Conteúdo |
|---|---|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | C4, diagramas de sequência, fluxos, extensibilidade |
| [AI_ENGINEERING.md](docs/AI_ENGINEERING.md) | Prompt engineering, grounding, avaliação, observabilidade |
| [GRAPH_MODELING_GUIDE.md](docs/GRAPH_MODELING_GUIDE.md) | Modelagem do Knowledge Graph |
| [GRAPHRAG_GUIDE.md](docs/GRAPHRAG_GUIDE.md) | Pipeline GraphRAG completo |
| [SOFTWARE_ENGINEERING.md](docs/SOFTWARE_ENGINEERING.md) | Princípios, SOLID, padrões arquiteturais |
| [CODING_STANDARDS.md](docs/CODING_STANDARDS.md) | Regras de codificação |
| [DESIGN_PATTERNS.md](docs/DESIGN_PATTERNS.md) | Padrões GoF adotados e justificativa |
| [TESTING_GUIDE.md](docs/TESTING_GUIDE.md) | Estratégia de testes |
| [DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) | Estratégia de deployment |
| [API_GUIDE.md](docs/API_GUIDE.md) | Contratos e convenções de API |
| [PROMPT_GUIDE.md](docs/PROMPT_GUIDE.md) | Catálogo e versionamento de prompts |
| [ROADMAP.md](docs/ROADMAP.md) | Roadmap e sprints |
| [REPOSITORY_STRUCTURE.md](docs/REPOSITORY_STRUCTURE.md) | Explicação de cada pasta |
| [requirements/](docs/requirements/) | Requisitos funcionais, não funcionais, use cases |
| [adr/](docs/adr/README.md) | Architecture Decision Records |
| [diagrams/](docs/diagrams/) | C4, UML, ER, diagramas de grafo |
| [project-management/](docs/project-management/) | Milestones, épicos, sprints |
| [engineering-handbook.md](docs/engineering-handbook.md) | Handbook de engenharia consolidado |

---

## 8. Como contribuir

Veja [`CONTRIBUTING.md`](CONTRIBUTING.md) para estratégia de branches, convenções de commit e práticas de Clean Code. Veja [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) para o código de conduta da comunidade.

## 9. Segurança

Para relatar vulnerabilidades, consulte [`SECURITY.md`](SECURITY.md).

## 10. Licença

A definir pelos mantenedores antes da primeira release pública (ver [`docs/ROADMAP.md`](docs/ROADMAP.md)).
