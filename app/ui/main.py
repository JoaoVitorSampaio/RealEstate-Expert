"""Streamlit Single-Page Chat Interface for RealEstate Expert Demo (Doc 10).

Pure HTTP client talking exclusively to the FastAPI backend via ``APIClient``.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

# Ensure project root is in sys.path when executed via `streamlit run app/ui/main.py`
_ROOT_DIR = Path(__file__).resolve().parent.parent.parent
if str(_ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(_ROOT_DIR))

import streamlit as st

from app.ui.api_client import APIClient, APIClientError

# ---------------------------------------------------------------------------
# Page Configuration & Constants
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="RealEstate Expert",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

GOLDEN_QUESTIONS = [
    "Quais apartamentos estão disponíveis perto da UFPB com orçamento de até R$ 300 mil?",
    "Quero uma casa pet-friendly em Tambaú ou Manaíra.",
    "Qual o melhor bairro para investir em imóveis?",
    "Esse imóvel na Cidade Universitária aceita financiamento pelo MCMV?",
    "Preciso de um imóvel para família com 2 filhos perto de escola boa.",
    "Quais são as regras para rescindir um contrato de aluguel?",
    "Recomende imóveis para o perfil da Juliana (jovem profissional, trabalha remoto).",
]

PROFILES = {
    "— nenhum —": None,
    "Ana (Aluguel R$ 2.5k)": "user-ana",
    "Bruno (Compra R$ 450k, família)": "user-bruno",
    "Carla (Investimento R$ 700k)": "user-carla",
}


def get_api_client() -> APIClient:
    """Return cached API client instance."""
    if "api_client" not in st.session_state:
        st.session_state.api_client = APIClient()
    return st.session_state.api_client


client = get_api_client()

# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ---------------------------------------------------------------------------
# Helper Renderers
# ---------------------------------------------------------------------------


def render_confidence_badge(confidence: str, reason: str) -> None:
    """Render colored confidence badge and reason."""
    badge_colors = {
        "Alto": "🟢",
        "Médio": "🟡",
        "Baixo": "🔴",
    }
    icon = badge_colors.get(confidence, "⚪")
    st.markdown(f"**Nível de Confiança:** {icon} **{confidence}** — *{reason}*")


def render_answer_details(data: dict[str, Any]) -> None:
    """Render answer text, confidence badge, collapsible evidence sections, and trace."""
    # 1. Main Answer Text
    st.markdown(data.get("answer", ""))

    # 2. Confidence Badge
    confidence = data.get("confidence", "Baixo")
    reason = data.get("confidence_reason", "")
    render_confidence_badge(confidence, reason)

    # 3. Evidence Sections
    entities = data.get("entities_used", [])
    relationships = data.get("relationships_used", [])
    graph_paths = data.get("graph_paths", [])
    sources = data.get("sources", [])

    if entities:
        with st.expander("🧩 Entidades Utilizadas"):
            for e in entities:
                st.markdown(f"- {e}")

    if relationships:
        with st.expander("🔗 Relacionamentos Utilizados"):
            for r in relationships:
                st.markdown(f"- {r}")

    if graph_paths:
        with st.expander("🛤️ Caminhos no Grafo"):
            for p in graph_paths:
                st.code(p, language="cypher")

    if sources:
        with st.expander("📄 Fontes Documentais"):
            for s in sources:
                st.markdown(f"- {s}")

    # 4. Human-Readable Technical Trace Panel (Doc 10 §2)
    trace = data.get("trace")
    if trace and isinstance(trace, dict):
        with st.expander("🔍 Trace técnico (Explicabilidade)"):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Intenção:** `{trace.get('intent_classified', 'desconhecida')}`")
                st.markdown(f"**Veredito Validação:** `{trace.get('validation_verdict', 'N/A')}`")
            with c2:
                st.markdown(f"**Entidades no Grafo:** `{trace.get('entities_count', 0)}`")
                st.markdown(f"**Trechos de Docs:** `{trace.get('doc_chunks_count', 0)}`")

            slots = trace.get("slots", {})
            if slots:
                st.markdown(f"**Slots identificados:** `{slots}`")

            cypher = trace.get("cypher_executed")
            if cypher:
                st.markdown("**Cypher Executada:**")
                st.code(cypher, language="cypher")

            params = trace.get("cypher_params")
            if params:
                st.markdown(f"**Parâmetros Cypher:** `{params}`")


# ---------------------------------------------------------------------------
# Sidebar Layout
# ---------------------------------------------------------------------------

with st.sidebar:
    st.title("🏠 RealEstate Expert")
    st.caption("Sistema Especialista Imobiliário · João Pessoa-PB")

    # 1. Health Status Indicator
    health_info = client.health()
    status = health_info.get("status", "down")
    memgraph_ok = health_info.get("memgraph", False)

    if status == "ok":
        st.success("🟢 API Conectada | Memgraph OK")
    elif status == "degraded":
        st.warning("🟡 API Degradada | Memgraph Indisponível")
    else:
        st.error("🔴 API Desconectada")

    st.divider()

    # 2. User Profile Selection
    selected_profile_label = st.selectbox(
        "Perfil do Usuário (Persona):",
        options=list(PROFILES.keys()),
        index=0,
    )
    active_profile_id = PROFILES[selected_profile_label]

    st.divider()

    # 3. Example Golden Questions
    st.subheader("💡 Perguntas Exemplo")
    for q in GOLDEN_QUESTIONS:
        if st.button(q, key=f"btn_{hash(q)}", use_container_width=True):
            st.session_state.pending_question = q
            st.rerun()

    st.divider()

    # 4. Graph Schema Viewer Panel
    if st.button("📊 Ver Schema do Grafo", use_container_width=True):
        try:
            schema = client.get_schema()
            st.session_state.schema_data = schema
        except APIClientError as err:
            st.error(f"Erro ao buscar schema: {err.detail}")

    if "schema_data" in st.session_state:
        sch = st.session_state.schema_data
        with st.expander("📌 Schema Atual", expanded=True):
            st.markdown(f"**Labels:** {', '.join(sch.get('labels', []))}")
            st.markdown(f"**Relacionamentos:** {', '.join(sch.get('relationship_types', []))}")
            st.markdown(f"**Propriedades:** {', '.join(sch.get('property_keys', []))}")

    # 5. Document Base Reindexing Button
    if st.button("🔄 Reindexar Documentos", use_container_width=True):
        with st.spinner("Indexando documentos no Chroma..."):
            try:
                ingest_res = client.ingest_documents()
                st.success(
                    f"✅ Concluído! Arquivos: {ingest_res.get('indexed_files')}, "
                    f"Chunks: {ingest_res.get('chunks')}, "
                    f"Ignorados: {ingest_res.get('skipped')}"
                )
            except APIClientError as err:
                st.error(f"Erro na reindexação: {err.detail}")


# ---------------------------------------------------------------------------
# Main Chat Area Layout
# ---------------------------------------------------------------------------

st.header("💬 Chat Imobiliário Especialista")
st.caption("Pergunte sobre imóveis, bairros, financiamento e regras em João Pessoa")

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            st.markdown(message["content"])
        else:
            render_answer_details(message["data"])

# Handle Pending Question from Sidebar Buttons or Chat Input
user_question = st.session_state.pending_question
if user_question is None:
    user_question = st.chat_input("Faça sua pergunta sobre imóveis em João Pessoa...")

if user_question:
    st.session_state.pending_question = None

    # Append User Message to History & Display
    st.session_state.messages.append({"role": "user", "content": user_question})
    with st.chat_message("user"):
        st.markdown(user_question)

    # Process Assistant Response via API
    with st.chat_message("assistant"):
        with st.spinner("Consultando o grafo de conhecimento e base de documentos..."):
            try:
                response_data = client.ask(user_question, profile_id=active_profile_id)
                render_answer_details(response_data)
                st.session_state.messages.append({"role": "assistant", "data": response_data})
            except APIClientError as err:
                error_msg = f"⚠️ **Erro na consulta:** {err.detail}"
                st.error(error_msg)
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "data": {
                            "answer": error_msg,
                            "confidence": "Baixo",
                            "confidence_reason": "Falha na comunicação com a API.",
                        },
                    }
                )
