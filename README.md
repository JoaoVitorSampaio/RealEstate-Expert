# 🏠 RealEstate Expert — Sistema Especialista Imobiliário

> **Sistema Especialista Híbrido baseado em GraphRAG, Document RAG e LLMs para Recomendação e Consulta Imobiliária em João Pessoa - PB.**

[![CI](https://github.com/JoaoVitorSampaio/RealEstate-Expert/actions/workflows/ci.yml/badge.svg)](https://github.com/JoaoVitorSampaio/RealEstate-Expert/actions/workflows/ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Framework](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![UI](https://img.shields.io/badge/Streamlit-1.40-red.svg)](https://streamlit.io/)
[![Graph Database](https://img.shields.io/badge/Memgraph-2.21-purple.svg)](https://memgraph.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## 📌 Visão Geral

O **RealEstate Expert** é um sistema especialista imobiliário projetado para responder perguntas complexas sobre compra, aluguel, investimento e regras imobiliárias na cidade de João Pessoa - PB.

Diferente das abordagens convencionais de RAG baseadas apenas em busca vetorial por similaridade, o RealEstate Expert utiliza uma arquitetura **Graph-First (GraphRAG)**: a estrutura de relacionamentos entre imóveis, bairros, pontos de interesse (POIs de educação, saúde, praias, linhas de ônibus) e perfis de usuários é explicitamente modelada em um Grafo de Conhecimento hospedado no **Memgraph**.

As regras contratuais e regulatórias (como regras de financiamento do Minha Casa Minha Vida e cláusulas de rescisão de aluguel) são consultadas via **Document RAG** vetorial com **ChromaDB**. Todo o fluxo de raciocínio, recuperação, fusão de contexto e validação anti-alucinação é orquestrado de forma transparente via **LangGraph**.

---

## 🏛️ Arquitetura do Sistema

O sistema adota os princípios de **Clean Architecture** e **Dependency Inversion Principle (DIP)**:

```mermaid
graph TD
    User([👤 Usuário]) <--> UI[🖥️ Streamlit UI\napp/ui/main.py]
    UI <-->|HTTP / REST| API[⚡ FastAPI Backend\napp/api/main.py]
    
    subgraph Composition Root
        API --> Dep[app/api/dependencies.py]
    end
    
    subgraph Core Domain & Services
        Dep --> AskSvc[AskService\napp/services/ask_service.py]
        AskSvc --> Graph[ExpertFlow Graph\napp/agents/workflow.py]
    end
    
    subgraph External Adapters & Storage
        Graph -->|Bolt / Cypher| MG[(🕸️ Memgraph KG\nbolt://localhost:7687)]
        Graph -->|Vector Search| Chroma[(📄 ChromaDB RAG\n.chroma/)]
        Graph -->|LLM Strategy| LLM[🤖 LLM Provider\nOpenAI / Gemini / Anthropic / Ollama]
    end
```

---

## 🚀 Inicio Rápido (Quickstart)

### Pré-requisitos
- [Docker Desktop](https://www.docker.com/) instalado e rodando.
- [Python 3.12](https://www.python.org/) e [Poetry](https://python-poetry.org/) instalados.

### Execução em 1 Comando (`make demo`)

1. Clone o repositório e acesse a pasta:
   ```bash
   git clone https://github.com/JoaoVitorSampaio/RealEstate-Expert.git
   cd RealEstate-Expert
   ```

2. Configure o arquivo `.env`:
   ```bash
   cp .env.example .env
   # Adicione sua chave OPENAI_API_KEY no arquivo .env
   ```

3. Execute a demonstração completa:
   ```bash
   make demo
   ```
   Este comando irá subir os containers Docker (Memgraph, API, UI), carregar a base de dados em grafo e indexar os documentos em vetor.

4. Acesse a interface no seu navegador:
   - **Streamlit UI:** `http://localhost:8501`
   - **Documentação da API (Swagger):** `http://localhost:8000/docs`
   - **Memgraph Lab UI (Inspector):** `http://localhost:3000` (quando ativado com `--profile dev`)

---

## ⚙️ Configuração (.env)

Toda a configuração é gerenciada via `pydantic-settings` em `app/utils/config.py`:

| Variável | Descrição | Padrão | Requerido |
|---|---|---|---|
| `LLM_PROVIDER` | Provider do LLM (`openai`, `gemini`, `anthropic`, `ollama`) | `openai` | Sim |
| `LLM_MODEL` | Modelo de geração | `gpt-4o-mini` | Sim |
| `EMBEDDING_PROVIDER` | Provider de embeddings | `openai` | Sim |
| `EMBEDDING_MODEL` | Modelo de embeddings | `text-embedding-3-small` | Sim |
| `OPENAI_API_KEY` | Chave de API OpenAI | `sk-...` | Se provider=openai |
| `MEMGRAPH_URI` | URI do Memgraph Bolt | `bolt://localhost:7687` | Sim |
| `CHROMA_DIR` | Diretório do banco vetorial Chroma | `.chroma` | Sim |
| `API_BASE_URL` | URL base do backend API | `http://localhost:8000` | Sim |
| `ENV` | Ambiente de execução (`dev` / `production`) | `dev` | Não |

> ⚠️ **Aviso de Consistência de Embeddings (R8):** Se você alterar o `EMBEDDING_MODEL` no `.env`, é obrigatório re-indexar a base vetorial executando `make index-docs` ou clicando no botão *"Reindexar Documentos"* na interface. O sistema possui um guardião de manifesto que rejeita buscas se o modelo for divergente.

---

## 🕸️ Grafo de Conhecimento (Memgraph KG)

O esquema do grafo reflete fielmente o domínio imobiliário de João Pessoa:

- **Nós (Labels):** `City`, `Neighborhood`, `Condominium`, `Property`, `Builder`, `Amenity`, `Bank`, `FinancingProgram`, `UserProfile`, `SchoolPOI`, `HospitalPOI`, `MallPOI`, `ParkPOI`, `BeachPOI`, `BusLinePOI`.
- **Relacionamentos:** `IN_NEIGHBORHOOD`, `NEAR`, `HAS_AMENITY`, `OFFERED_BY`, `ACCEPTS`, `SERVED_BY`, `PREFERS_PROFILE`.

### Exemplo de Consulta Cypher Manual no Memgraph Lab
```cypher
MATCH (p:Property)-[r:NEAR]->(u:UniversityPOI {name: "UFPB"})
WHERE p.price <= 300000
RETURN p.title, p.price, r.distance_meters
ORDER BY r.distance_meters ASC
LIMIT 5;
```

---

## 🔄 Como Funciona o Pipeline GraphRAG

1. **Intenção & Extração de Slots:** A pergunta do usuário é classificada em uma das intenções mapeadas (`search_near_poi`, `family_recommendation`, `mcmv_eligibility`, etc.) e os slots (orçamento, bairro, POI) são extraídos.
2. **Adquisição Cypher:** Se a consulta for padrão, utiliza-se um template parametrizado seguro; se for ad-hoc, um gerador LLM produz a Cypher.
3. **Validação Estrita de Cypher:** A consulta passa por um validador de sintaxe e segurança (rejeita cláusulas de escrita como `CREATE`, `DELETE`, `SET`).
4. **Execução no Memgraph:** A busca no grafo recupera as entidades e relacionamentos exatos.
5. **Busca Vetorial em Documentos (Document RAG):** Se a intenção demandar regras regulatórias, o ChromaDB recupera os trechos mais relevantes.
6. **Fusão de Contexto:** O grafo (fatos estruturados) e os documentos são fundidos prioritariamente (KG em primeiro lugar).
7. **Geração Fundamentada:** O LLM gera a resposta citando explicitamente os identificadores `[E#]`, `[R#]` e `[D#]`.
8. **Validação Anti-alucinação:** O validador verifica se as citações existem na evidência recuperada. Se houver falha ou ausência de dados, a confiança é rebaixada para **Baixo**.

---

## 💡 As 7 Perguntas de Demonstração

1. *"Quais apartamentos estão disponíveis perto da UFPB com orçamento de até R$ 300 mil?"*
2. *"Quero uma casa pet-friendly em Tambaú ou Manaíra."*
3. *"Qual o melhor bairro para investir em imóveis?"*
4. *"Esse imóvel na Cidade Universitária aceita financiamento pelo MCMV?"*
5. *"Preciso de um imóvel para família com 2 filhos perto de escola boa."*
6. *"Quais são as regras para rescindir um contrato de aluguel?"*
7. *"Recomende imóveis para o perfil da Juliana (jovem profissional, trabalha remoto)."*

---

## 🧪 Testes e Qualidade

O projeto possui uma suíte completa de testes automatizados com suporte a cobertura:

```bash
# Executar verificação completa de qualidade (linter + tipagem + testes unitários e arquitetura)
make check

# Executar testes unitários e de arquitetura
poetry run pytest tests/unit tests/architecture -v

# Executar testes que exigem o container Memgraph ativo
make test-graph

# Gerar relatório de cobertura de código
poetry run pytest --cov=app --cov-report=term-missing
```

### Regras de Fronteira da Arquitetura (`test_boundaries.py`)
- `chromadb` apenas no pacote `app/rag/`
- Drivers de banco de grafo apenas em `app/graph/` e `app/repositories/`
- `langgraph` apenas no pacote `app/agents/`
- `fastapi` apenas no pacote `app/api/`
- `streamlit` apenas no pacote `app/ui/`
- A interface `app/ui/` é um cliente HTTP puro sem importações de módulos internos de `app.*`

---

## 📂 Estrutura do Repositório

```
projeto-final/
├── app/
│   ├── agents/          # Orquestração LangGraph e nós do ExpertFlow
│   ├── api/             # Camada HTTP FastAPI, routers, middlewares e composition root
│   ├── graph/           # Repositório Memgraph, templates Cypher e validação
│   ├── llm/             # Estratégia e clientes de LLM (OpenAI, Gemini, Anthropic, Ollama)
│   ├── models/          # Entidades do domínio, evidências e modelos Pydantic
│   ├── rag/             # Chunking Markdown, indexador e retriever ChromaDB
│   ├── repositories/    # Interfaces de portas (DIP seam)
│   ├── schemas/         # Modelos de request/response Pydantic v2
│   ├── services/        # Serviços de aplicação (AskService, SchemaService, IngestionService)
│   ├── ui/              # Interface Web Streamlit (single-page app)
│   └── utils/           # Configuração (pydantic-settings) e logging estruturado
├── data/
│   ├── csv/             # 22 arquivos CSV com os dados estruturados de João Pessoa
│   ├── documents/       # Documentos Markdown com regras regulatórias
│   └── SOURCES.md       # Proveniência dos dados
├── docker/              # Dockerfiles para API e UI
├── docs/                # Toda a documentação — ver docs/README.md (índice)
│   ├── 00..13-*.md      # Especificação mestre do sistema
│   ├── adr/             # Decisões de arquitetura (ADR-001..009)
│   ├── architecture/    # Visões C4 e avaliação de padrões
│   ├── handbook/        # Guias de engenharia (código, testes, grafo, prompts)
│   ├── requirements/    # Requisitos, casos de uso, rastreabilidade
│   ├── relatorio/       # Artigo final no template SBC (PDF)
│   └── apresentacao/    # Slides da defesa + roteiro de falas
├── graph/               # Scripts Cypher de schema, restrições e carga
├── tests/
│   ├── architecture/    # Testes de fronteira e importações
│   ├── fakes/           # Fakes em memória dos ports para testes unitários isolados
│   ├── integration/     # Testes de integração end-to-end
│   └── unit/            # Testes unitários dos serviços e componentes
├── docker-compose.yml   # Orquestração dos containers
├── Makefile             # Automação de comandos do projeto
└── pyproject.toml       # Gerenciamento de dependências Poetry
```

---

## 📚 Documentação

**[`docs/README.md`](docs/README.md) é o índice completo** — comece por ele.
Atalhos para os pontos de entrada mais usados:

| Quero… | Ir para |
|---|---|
| entender a arquitetura em 2 páginas | [`ARCHITECTURE.md`](ARCHITECTURE.md) |
| a especificação do sistema | [`docs/00`–`docs/13`](docs/README.md#especificação-mestre-0013) |
| saber por que algo foi decidido assim | [`docs/adr/`](docs/adr/) |
| escrever código no padrão do projeto | [`docs/handbook/`](docs/handbook/) |
| contribuir (branches, commits, PR) | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| apresentar/demonstrar o sistema | [`docs/demo-roteiro.md`](docs/demo-roteiro.md) · [`docs/apresentacao/`](docs/apresentacao/) |
| o artigo acadêmico final | [`docs/relatorio/`](docs/relatorio/) |

---

## 👥 Equipe do Projeto

- **Vinicius:** Responsável pelas trilhas de Document RAG (Fase 8), API FastAPI (Fase 10) e Streamlit UI (Fase 11).
- **João Vitor Sampaio:** Responsável pelo Expert Agent e LangGraph Workflow.
- **Allan & Luiz:** Responsáveis pela modelagem do Knowledge Graph, adaptadores de dados e ingestão.

---

## 📜 Licença

Este projeto está licenciado sob a licença [MIT](LICENSE).
