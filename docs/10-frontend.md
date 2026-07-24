# Document 10 — Frontend (Streamlit)

> **RealEstate Expert** — Specification, Phase 10
> **Depends on:** Documents 00–09
> **Rule for the agent:** Implemented in Prompt 10 (`app/ui/` — nothing else). The UI is deliberately simple: one page, built for the live demo.

---

## 1. Layout

```
┌────────────────────────────────────────────────────────────┐
│  🏠 RealEstate Expert — Sistema Especialista Imobiliário   │
│  (KG + GraphRAG + RAG + LLM · João Pessoa-PB)              │
├──────────────┬─────────────────────────────────────────────┤
│ SIDEBAR      │  CHAT                                       │
│              │   [histórico de mensagens da sessão]        │
│ Perfil:      │                                             │
│ (selectbox)  │   Usuário: "Quero morar perto da UFPB…"     │
│  — nenhum —  │   Expert:  Resposta em PT                   │
│  Ana         │      ┌───────────────────────────────────┐  │
│  Bruno       │      │ 🎯 Confiança: Alto — justificativa │  │
│  Carla       │      ├ 🧩 Entidades utilizadas            │  │
│              │      ├ 🔗 Relacionamentos utilizados      │  │
│ Perguntas de │      ├ 🛤️ Caminho no grafo                │  │
│ exemplo:     │      ├ 📄 Fontes documentais              │  │
│ [7 botões]   │      └ 🔍 Trace técnico (expander)        │  │
│              │                                             │
│ Status:      │   [chat_input: "Faça sua pergunta..."]      │
│ ● API  ● KG  │                                             │
└──────────────┴─────────────────────────────────────────────┘
```

## 2. Behavior

- **Chat**: `st.chat_message` / `st.chat_input`; history in `st.session_state` (UI memory only — each `/ask` call remains single-turn per Doc 08).
- **Answer card**: main text rendered as Markdown; below it, four collapsible sections mapped 1:1 from `AskResponse` fields (`entities_used`, `relationships_used`, `graph_paths`, `sources`). Confidence rendered as a colored badge: Alto=green, Médio=amber, Baixo=red.
- **Trace expander** ("🔍 Como o sistema respondeu"): intent + slots, acquisition path, Cypher executed (code block), row/chunk counts, latency. This panel is the demo's explainability money-shot — it must be readable, not a JSON dump.
- **Profile selectbox**: options loaded from a small `GET`-less static list or `profiles.csv` mirror in config; selection passes `profile_id` on `/ask`. "— nenhum —" sends no profile.
- **Example-question buttons**: the seven demo questions of Doc 03 §8; clicking submits the question as if typed.
- **Status pills**: sidebar polls `GET /health` on load; red pill + guidance message when API/KG down (never a stack trace).
- **Errors**: problem-details rendered as a friendly `st.error` with the correlation id in small text.
- **Latency UX**: `st.spinner("Consultando o grafo de conhecimento…")`; if `latency_ms > 15000`, show a gentle note (demo target, Doc 00 §6.2).

## 3. Implementation constraints

- Single file `app/ui/main.py` + `app/ui/api_client.py` (thin `httpx` wrapper, `API_BASE_URL` from env, timeout 60 s, no retries on `/ask`).
- The UI **never** touches Memgraph/Chroma directly — only the API (architecture test greps imports).
- No custom CSS beyond `st.set_page_config` + minimal markdown; visual polish is not a grading criterion, explainability is.
- pt-BR strings throughout; no i18n framework.

## 4. Acceptance criteria (Prompt 10)

1. `make demo` → open `localhost:8501` → click each of the 7 example buttons → all return grounded answers with populated entity/relationship sections.
2. Selecting persona "Ana" changes the `profile_recommendation` answer (shared-bus-line justification appears).
3. Stopping Memgraph turns the KG pill red and `/ask` shows the friendly 503 message.
4. Trace expander shows the exact Cypher for every graph-backed answer.

---

**End of Document 10. Next: Document 11 (Testing).**
