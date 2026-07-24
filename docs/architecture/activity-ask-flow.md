# Activity Diagram — The Ask Use Case

> Activity/flowchart view of UC-ask (`docs/requirements/06-use-cases.md`), showing decision points and the not-found/conflict/error branches as one connected flow. Complements the kit's sequence diagram (Doc 13 diagram 02) and state machine (Doc 13 diagram 03) — this is the *decision-oriented* view: every branch that can change the outcome.

```mermaid
flowchart TD
    start([POST /ask received]) --> validate{question 3–500 chars?<br/>profile_id valid if present?}
    validate -->|No| err422["422 / 404<br/>problem-details"]
    validate -->|Yes| intent[intent_node: classify + extract slots]

    intent --> parseok{JSON parsed?}
    parseok -->|No, retry available| intent
    parseok -->|No, retry exhausted| general[intent = general_search]
    parseok -->|Yes| acquire
    general --> acquire[Cypher acquisition]

    acquire --> tmpl{template matches<br/>+ slots available?}
    tmpl -->|Yes| fill[fill template $params]
    tmpl -->|No| gen[LLM fallback generation]
    fill --> valcy[Cypher validation gate]
    gen --> valcy

    valcy --> valok{5 checks pass?}
    valok -->|No, 1st failure| gen
    valok -->|No, 2nd failure| nfg[GraphEvidence = not_found]
    valok -->|Yes| exec{Memgraph reachable?}
    exec -->|No| err503["503 GraphUnavailable"]
    exec -->|Yes| traverse[traverse + expand + rank]

    traverse --> docbranch{intent needs documents?}
    nfg --> docbranch
    docbranch -->|Yes| docret[doc_retriever: reformulate,<br/>filter by doc_type, top-k, threshold]
    docbranch -->|No| merge
    docret --> merge[merge_context_node]

    merge --> conflict{graph vs doc<br/>numeric conflict?}
    conflict -->|Yes| flagconf[flag CONFLITOS<br/>graph value prevails]
    conflict -->|No| empty
    flagconf --> empty{evidence empty?}
    empty -->|Yes| emptymark[emit CONTEXTO VAZIO]
    empty -->|No| genllm
    emptymark --> genllm[generation_node:<br/>system prompt + question + context]

    genllm --> llmok{LLM provider ok?}
    llmok -->|No| err502["502 LLMProviderError"]
    llmok -->|Yes| parse{output format parseable?}
    parse -->|No, retry| genllm
    parse -->|No, 2nd| degrade[safe not-found, confidence=Baixo]
    parse -->|Yes| avnode[answer_validator_node:<br/>5 checks + rubric downgrade-only]

    avnode --> avok{checks pass?}
    avok -->|No, 1st| genllm
    avok -->|No, 2nd| degrade
    avok -->|Yes| ok[GroundedAnswer + trace]
    degrade --> ok

    ok --> resp([200 AskResponse])
    err422 --> respE([error response + X-Correlation-Id])
    err503 --> respE
    err502 --> respE
```

## Reading guide — the three distinct "unhappy" outcomes

This flowchart deliberately separates three things that a naive reading would conflate:

1. **Not found (content)** — the graph/documents genuinely don't cover the question (`not_found` → `CONTEXTO VAZIO` → honest answer, `confidence=Baixo`). This is a **200 OK success** — the system worked correctly (Doc 08 §6). It is *not* an error.
2. **Safe degradation (generation/validation)** — the LLM produced something unusable (unparseable or failing validation twice). Also a **200 OK** with a safe not-found answer — the pipeline protected the user from a bad answer (Doc 08 §3, §5).
3. **Technical error (infrastructure)** — Memgraph down (503), LLM provider down after retries (502), bad request (422/404). These are **genuine error responses** with problem-details bodies (Doc 09 §3).

Collapsing any of these into the others is the single most common way a GraphRAG system misrepresents its own reliability — the whole point of the branch structure here is that "I don't know" (1, 2) and "I'm broken" (3) travel down visibly different paths and produce visibly different responses. This mirrors the API error-model design already fixed in `docs/requirements/06-use-cases.md` exception flows E1–E5.
