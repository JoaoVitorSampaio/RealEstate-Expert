# Document 13 — Diagramas (UML / Mermaid)

> Diagramas oficiais do kit, em Mermaid (renderizam nativamente no GitHub). As fontes são os próprios blocos ```mermaid deste documento — para o relatório acadêmico, cole o bloco desejado em [mermaid.live](https://mermaid.live) e exporte SVG/PNG.

| # | Diagrama | Tipo UML equivalente | Fonte |
|---|---|---|---|
| 1 | Componentes e camadas | Diagrama de componentes | Docs 02 §2 |
| 2 | Sequência do `POST /ask` | Diagrama de sequência | Docs 02 §3, 06, 08 |
| 3 | Fluxo LangGraph (ExpertFlow) | Máquina de estados | Doc 02 §3 |
| 4 | Esquema do Knowledge Graph | Modelo conceitual (grafo de propriedades) | Docs 01, 03 |
| 5 | Ports & Adapters (DIP) | Diagrama de classes | Doc 02 §1.1 |
| 6 | Implantação (docker compose) | Diagrama de implantação | Doc 04 |

## Diagrama 01 — componentes

```mermaid
flowchart TB
    subgraph client["Cliente"]
        UI["Streamlit UI<br/>(chat + trace panel)"]
    end

    subgraph api["FastAPI"]
        ASK["POST /ask"]
        ING["POST /ingest/documents"]
        SCH["GET /graph/schema"]
        HLT["GET /health"]
        DEP["dependencies.py<br/>(composition root)"]
    end

    subgraph services["Service Layer"]
        ASV["AskService"]
        ISV["IngestionService"]
        SSV["SchemaService"]
    end

    subgraph flow["LangGraph — ExpertFlow"]
        IN["intent_node"]
        GR["graph_retriever<br/>(GraphRAG)"]
        DR["doc_retriever<br/>(RAG)"]
        MC["merge_context_node"]
        GEN["generation_node"]
        AV["answer_validator_node"]
    end

    subgraph ports["Ports (Protocols)"]
        PGR["GraphRepository"]
        PDR["DocumentRetriever"]
        PLL["LLMClient"]
    end

    subgraph adapters["Adapters / Infra"]
        MEM[("Memgraph<br/>Bolt 7687")]
        CHR[("ChromaDB<br/>persistido")]
        LLM["OpenAI | Gemini |<br/>Anthropic | Ollama"]
    end

    UI -->|HTTP JSON| ASK
    ASK --> ASV --> flow
    ING --> ISV
    SCH --> SSV
    IN --> GR
    IN -.->|intents com documentos| DR
    GR --> MC
    DR --> MC
    MC --> GEN --> AV
    AV -.->|1 loop corretivo| GEN
    GR --> PGR --> MEM
    DR --> PDR --> CHR
    IN --> PLL
    GEN --> PLL --> LLM
    ISV --> PGR
    ISV --> PDR
    SSV --> PGR
    AV -->|GroundedAnswer + trace| ASK
```

## Diagrama 02 — sequencia ask

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant UI as Streamlit UI
    participant API as FastAPI /ask
    participant AS as AskService
    participant INT as intent_node
    participant GR as graph_retriever
    participant VAL as Cypher Validator
    participant MG as Memgraph
    participant DR as doc_retriever
    participant CH as ChromaDB
    participant MC as merge_context
    participant LLM as LLM (generation)
    participant AV as answer_validator

    U->>UI: "Quero morar perto da UFPB até R$ 2.000"
    UI->>API: POST /ask {question, profile_id?}
    API->>AS: ask(question)
    AS->>INT: classificar intenção
    INT->>LLM: prompt intent (JSON estrito)
    LLM-->>INT: {intent: search_near_poi, slots: {poi: UFPB, budget: 2000}}
    INT-->>GR: Intent + slots
    GR->>GR: template match (Q1)
    GR->>VAL: validar Cypher
    VAL-->>GR: ok (read-only, schema, LIMIT)
    GR->>MG: MATCH ... $params
    MG-->>GR: rows + paths
    GR->>MG: expansão 1 hop (limitada)
    MG-->>GR: vizinhança informativa
    GR-->>MC: GraphEvidence {E#, R#, caminhos, cypher}
    Note over DR,CH: intent sem documentos →<br/>branch RAG não executa
    MC->>MC: bloco de contexto (KG primeiro, IDs estáveis)
    MC->>LLM: system prompt + pergunta + contexto
    LLM-->>AV: rascunho no FORMATO DE SAÍDA
    AV->>AV: citações existem? formato ok?<br/>rubrica de confiança (downgrade-only)
    alt validação falha
        AV->>LLM: 1 regeneração corretiva
        LLM-->>AV: novo rascunho
    end
    AV-->>AS: GroundedAnswer + trace
    AS-->>API: AskResponse
    API-->>UI: JSON (resposta, entidades, relações, caminho, confiança, trace)
    UI-->>U: card de resposta + painéis de explicabilidade
```

## Diagrama 03 — langgraph fluxo

```mermaid
stateDiagram-v2
    [*] --> intent_node : question (PT)

    intent_node --> graph_retriever : sempre
    intent_node --> doc_retriever : intent requer documentos<br/>(financing, legal, investment...)

    state graph_retriever {
        [*] --> acquisition
        acquisition --> validation : template match<br/>ou geração LLM
        validation --> traversal : aprovado
        validation --> acquisition : rejeitado<br/>(1 regeneração)
        validation --> not_found_g : 2ª falha
        traversal --> expansion : rows + paths
        expansion --> ranking
        ranking --> [*] : GraphEvidence
        not_found_g --> [*] : GraphEvidence(not_found)
    }

    graph_retriever --> merge_context_node
    doc_retriever --> merge_context_node : DocEvidence<br/>(threshold aplicado)

    merge_context_node --> generation_node : bloco de contexto<br/>KG > documentos, IDs E#/R#/D#
    generation_node --> answer_validator_node : rascunho

    state answer_validator_node {
        [*] --> checks
        checks --> ok : formato + citações +<br/>confiança coerente
        checks --> retry : falha (1ª vez)
        checks --> degrade : falha (2ª vez)
    }

    answer_validator_node --> generation_node : retry (loop corretivo único)
    answer_validator_node --> [*] : GroundedAnswer<br/>(ok ou degradação segura "não encontrado")
```

## Diagrama 04 — knowledge graph schema

```mermaid
flowchart LR
    classDef core fill:#1f6feb,stroke:#0d419d,color:#fff
    classDef geo fill:#238636,stroke:#144620,color:#fff
    classDef poi fill:#8957e5,stroke:#553098,color:#fff
    classDef fin fill:#d29922,stroke:#845306,color:#fff
    classDef user fill:#da3633,stroke:#8e1519,color:#fff

    P["Property<br/>:Apartment|:House|:Land<br/>─────────────<br/>id, title, transaction,<br/>price_sale, price_rent,<br/>area_m2, bedrooms,<br/>pets_allowed, ..."]:::core
    N["Neighborhood<br/>─────────────<br/>name, security_index,<br/>mobility_index,<br/>infrastructure_index,<br/>avg_price_m2_sale,<br/>appreciation_rate_yoy"]:::geo
    C["City<br/>name, state"]:::geo
    CO["Condominium<br/>name, security_24h, gated"]:::core
    B["Builder<br/>name, segment,<br/>reputation_score"]:::core
    A["Amenity<br/>name, category"]:::core

    S["School<br/>type, ideb_score"]:::poi
    H["Hospital<br/>emergency, public"]:::poi
    SM["ShoppingMall"]:::poi
    PK["Park"]:::poi
    BE["Beach"]:::poi
    UN["University<br/>acronym"]:::poi
    BL["BusLine<br/>line_number"]:::poi

    F["FinancingProgram<br/>name, max_property_value,<br/>min_down_payment_pct"]:::fin
    BK["Bank<br/>name"]:::fin

    UP["UserProfile<br/>─────────────<br/>id, budget_max,<br/>transaction_goal,<br/>has_children, has_pet,<br/>works_remote"]:::user

    P -->|LOCATED_IN| N
    N -->|BELONGS_TO| C
    P -->|"PART_OF (0..1)"| CO
    CO -->|LOCATED_IN| N
    P -->|"BUILT_BY {year}"| B
    P -->|HAS_AMENITY| A
    CO -->|HAS_AMENITY| A

    P -->|"NEAR {distance_m ≤ 1500}"| S
    P -->|"NEAR {distance_m}"| H
    P -->|"NEAR {distance_m}"| SM
    P -->|"NEAR {distance_m}"| PK
    P -->|"NEAR {distance_m}"| BE
    P -->|"NEAR {distance_m}"| UN
    N -.->|"NEAR (nível bairro)"| BE
    N -.->|"NEAR (nível bairro)"| UN
    N -->|SERVED_BY| BL

    P -->|ACCEPTS| F
    F -->|OFFERED_BY| BK

    UP -->|"PREFERS_NEIGHBORHOOD {weight}"| N
    UP -->|WORKS_IN| N
    UP -->|"INTERESTED_IN {created_at}"| P
```

## Diagrama 05 — ports adapters

```mermaid
classDiagram
    direction LR

    class GraphRepository {
        <<Protocol>>
        +run_read(cypher, params) GraphEvidence
        +expand(node_keys, hops) GraphEvidence
        +schema() SchemaSnapshot
    }
    class DocumentRetriever {
        <<Protocol>>
        +retrieve(query, doc_types, top_k) DocEvidence
    }
    class LLMClient {
        <<Protocol>>
        +complete(system, user, temperature) str
        +embed(texts) list~vector~
    }
    class EvidenceSource {
        <<Protocol>>
        +retrieve(question, intent) Evidence
    }

    class MemgraphRepository {
        -driver: BoltDriver
    }
    class ChromaRetriever {
        -client: PersistentClient
        -manifest: Manifest
    }
    class OpenAIClient
    class GeminiClient
    class AnthropicClient
    class OllamaClient

    class GraphRAGSource
    class DocumentRAGSource
    class PriceModelSource {
        <<future — seam ML>>
    }

    class AskService {
        +ask(question, profile_id) GroundedAnswer
    }
    class ExpertFlow {
        <<LangGraph>>
        +ainvoke(state) ExpertState
    }
    class IngestionService {
        +seed_graph() LoadReport
        +index_documents() IndexReport
    }

    GraphRepository <|.. MemgraphRepository : implements
    DocumentRetriever <|.. ChromaRetriever : implements
    LLMClient <|.. OpenAIClient
    LLMClient <|.. GeminiClient
    LLMClient <|.. AnthropicClient
    LLMClient <|.. OllamaClient

    EvidenceSource <|.. GraphRAGSource
    EvidenceSource <|.. DocumentRAGSource
    EvidenceSource <|.. PriceModelSource

    GraphRAGSource --> GraphRepository : depende da porta
    DocumentRAGSource --> DocumentRetriever : depende da porta
    ExpertFlow --> EvidenceSource
    ExpertFlow --> LLMClient
    AskService --> ExpertFlow
    IngestionService --> GraphRepository
    IngestionService --> DocumentRetriever

    note for MemgraphRepository "único módulo que importa o driver Bolt"
    note for ChromaRetriever "único módulo que importa chromadb"
    note for PriceModelSource "Doc 00 §6.4 — integração futura sem refatorar"
```

## Diagrama 06 — deployment

```mermaid
flowchart TB
    subgraph host["Máquina do usuário (Docker + Make)"]
        subgraph compose["docker compose (rede bridge única)"]
            subgraph sui["container: ui"]
                ST["Streamlit :8501"]
            end
            subgraph sapi["container: api"]
                FA["FastAPI + LangGraph :8000"]
                CHE["ChromaDB embutido<br/>(PersistentClient)"]
            end
            subgraph smg["container: memgraph"]
                MG[("Memgraph :7687<br/>imagem pinada")]
            end
            subgraph slab["container: lab (profile dev)"]
                LB["Memgraph Lab :3000"]
            end
        end
        V1[("volume<br/>memgraph_data")]
        V2[("volume<br/>chroma_data")]
        D1["./graph/*.cypher (ro)"]
        D2["./data/csv, ./data/documents (ro)"]
    end

    EXT["Provedor LLM externo<br/>OpenAI | Gemini | Anthropic"]
    OLL["Ollama no host<br/>(alternativa sem custo)"]
    BR["Navegador"]

    BR -->|:8501| ST
    ST -->|API_BASE_URL http://api:8000| FA
    FA -->|bolt://memgraph:7687<br/>depends_on: service_healthy| MG
    FA --- CHE
    CHE --- V2
    MG --- V1
    MG --- D1
    FA --- D2
    FA -->|HTTPS + API key .env| EXT
    FA -.->|OLLAMA_BASE_URL| OLL
    BR -.->|:3000 dev| LB
    LB -.-> MG
```
