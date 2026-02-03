import os
import json
import uuid
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st


# =========================
# Config
# =========================
st.set_page_config(page_title="Abyss Precision", layout="centered")

API_URL = os.getenv("API_URL", "http://127.0.0.1:5000/ask")
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
HISTORY_DIR = Path(__file__).resolve().parent / ".chat_history"
HISTORY_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_SUGGESTIONS = [
    "Quais são as especificações técnicas do DeepDive 1000M?",
    "Como ajustar a hora e a data?",
    "Como acionar a garantia?",
    "Quais assistências técnicas autorizadas existem em São Paulo?",
    "Meu atendimento número 2 está finalizado?",
    "Qual foi o defeito do atendimento 3?",
]


# =========================
# Helpers
# =========================
def _history_path(client_id: str) -> Path:
    return HISTORY_DIR / f"{client_id}.json"


def save_history(client_id: str, messages: list[dict]) -> None:
    payload = {
        "client_id": client_id,
        "saved_at": datetime.utcnow().isoformat(),
        "messages": messages,
    }
    _history_path(client_id).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_history(client_id: str) -> list[dict]:
    p = _history_path(client_id)
    if not p.exists():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data.get("messages", []) or []
    except Exception:
        return []


def new_chat() -> None:
    st.session_state.client_id = str(uuid.uuid4())
    st.session_state.messages = []
    st.session_state.active_suggestion = ""


def clear_chat() -> None:
    st.session_state.messages = []
    st.session_state.active_suggestion = ""
    # limpa também o arquivo do chat atual
    try:
        _history_path(st.session_state.client_id).unlink(missing_ok=True)
    except Exception:
        pass


def api_health() -> tuple[bool, str]:
    try:
        health_url = API_URL.replace("/ask", "/health")
        r = requests.get(health_url, timeout=3)
        if r.status_code == 200:
            return True, "online"
        return False, f"status={r.status_code}"
    except Exception as e:
        return False, "offline"


def ask_question(question: str) -> tuple[str, list[str]]:
    payload = {"client_id": st.session_state.client_id, "question": question}
    r = requests.post(API_URL, json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    return data.get("answer", ""), data.get("sources", []) or []


def export_chat_markdown(messages: list[dict]) -> str:
    lines = ["# Abyss Precision Assistant — Chat Export", ""]
    for m in messages:
        role = "Usuário" if m["role"] == "user" else "Assistente"
        lines.append(f"## {role}")
        lines.append(m["content"])
        if m.get("sources"):
            lines.append(f"**Fontes:** {', '.join(m['sources'])}")
        lines.append("")
    return "\n".join(lines)


# =========================
# Session init
# =========================
if "client_id" not in st.session_state:
    st.session_state.client_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = load_history(st.session_state.client_id)

if "show_sources" not in st.session_state:
    st.session_state.show_sources = True

if "active_suggestion" not in st.session_state:
    st.session_state.active_suggestion = ""


# =========================
# Style (dark-ish, clean)
# =========================
st.markdown(
    """
    <style>
      /* Reduce top padding */
      .block-container { padding-top: 1.2rem; }

      /* Chat bubble spacing */
      [data-testid="stChatMessage"] { padding: 0.75rem 0.75rem; border-radius: 14px; }

      /* Subtle captions */
      .stCaption { opacity: 0.85; }

      /* Sidebar spacing */
      section[data-testid="stSidebar"] .block-container { padding-top: 1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================
# Sidebar (ChatGPT-like controls)
# =========================
with st.sidebar:
    st.markdown("## Abyss Precision")
    st.caption("DeepDive 1000M • Suporte técnico e atendimentos")

    ok, status = api_health()
    st.markdown(f"**API:** {'🟢' if ok else '🔴'} {status}")

    st.divider()

    st.markdown("### Ações")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Novo chat", use_container_width=True):
            new_chat()
            st.rerun()
    with c2:
        if st.button("Limpar", use_container_width=True):
            clear_chat()
            st.rerun()

    st.toggle("Mostrar fontes", key="show_sources")

    st.divider()

    st.markdown("### Sugestões")
    st.caption("Clique para enviar uma pergunta rápida.")
    for s in DEFAULT_SUGGESTIONS:
        if st.button(s, use_container_width=True):
            st.session_state.active_suggestion = s
            st.rerun()

    st.divider()

    st.markdown("### Exportar conversa")
    if st.session_state.messages:
        md = export_chat_markdown(st.session_state.messages)
        st.download_button(
            "Baixar .md",
            data=md.encode("utf-8"),
            file_name="chat_export.md",
            mime="text/markdown",
            use_container_width=True,
        )
    else:
        st.caption("Sem mensagens para exportar ainda.")

    st.divider()

    st.markdown("### Sobre")
    st.caption(
        "Este assistente responde com base nos documentos (Manual, Garantia, Autorizadas) "
        "e também consulta atendimentos técnicos via banco de dados."
    )


# =========================
# Header (center)
# =========================
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    img_path = ASSETS_DIR / "relogio.jpg"
    if img_path.exists():
        st.image(str(img_path), width=260)

st.markdown("<h2 style='text-align:center;'>Abyss Precision Assistant</h2>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:gray;'>Suporte técnico • DeepDive 1000M</p>", unsafe_allow_html=True)
st.divider()


# =========================
# Render chat history
# =========================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if st.session_state.show_sources and msg.get("sources"):
            st.caption("Fontes: " + ", ".join(msg["sources"]))


# =========================
# Input (supports suggestion click)
# =========================
prefill = st.session_state.active_suggestion
prompt = st.chat_input("Digite sua pergunta…")

# If user clicked a suggestion, auto-send it once
if prefill and not prompt:
    prompt = prefill
    st.session_state.active_suggestion = ""


if prompt:
    # add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    save_history(st.session_state.client_id, st.session_state.messages)

    with st.chat_message("user"):
        st.markdown(prompt)

    # assistant
    with st.chat_message("assistant"):
        with st.spinner("Analisando…"):
            try:
                answer, sources = ask_question(prompt)
                st.markdown(answer)
                if st.session_state.show_sources and sources:
                    st.caption("Fontes: " + ", ".join(sources))

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer, "sources": sources}
                )
                save_history(st.session_state.client_id, st.session_state.messages)

            except Exception:
                st.error("Não consegui consultar a API. Verifique se o backend está rodando e tente novamente.")