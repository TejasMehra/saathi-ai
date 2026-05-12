import streamlit as st
import os
import requests
from dotenv import load_dotenv

# ── Config ──────────────────────────────────────────────────────────────────
load_dotenv()
# Works on Streamlit Cloud (st.secrets) AND locally (.env)
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))
MODEL = "gemini-2.5-flash"
API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}"
    f":generateContent?key={GEMINI_API_KEY}"
)

# ── System prompt ────────────────────────────────────────────────────────────
try:
    with open("prompt.txt", "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except FileNotFoundError:
    SYSTEM_PROMPT = "You are Saathi, a gentle and emotionally supportive grief companion."

# ── Page setup ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Saathi — Grief Support Companion",
    page_icon="🕊️",
    layout="centered",
)

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []


# ── Gemini call via REST ──────────────────────────────────────────────────────
def get_response(user_message: str) -> str:
    # Build conversation turns
    contents = []
    for msg in st.session_state.messages:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({"role": role, "parts": [{"text": msg["content"]}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "topP": 0.9,
            "maxOutputTokens": 1024,
        },
    }

    resp = requests.post(API_URL, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🕊️ Saathi")
    st.caption("A gentle space for grief, remembrance & healing")
    st.divider()

    st.markdown("**About**")
    st.markdown(
        "Saathi is a compassionate AI companion. "
        "It helps you talk through difficult emotions after losing someone."
    )
    st.divider()

    st.markdown("**Supports**")
    st.markdown("🇬🇧 English · 🇮🇳 Hindi / Hinglish · ⚡ Gen Z Mode")
    st.divider()

    st.markdown("**⚠️ Note**")
    st.caption(
        "Saathi is not a replacement for professional help. "
        "In a crisis, call **112** (India) or a trusted person."
    )
    st.divider()

    if st.button("🗑️ Clear chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.caption("Powered by Gemini 2.5 Flash")


# ── Main UI ───────────────────────────────────────────────────────────────────
st.title("Saathi 🕊️")
st.subheader("Your gentle grief companion")

if not GEMINI_API_KEY:
    st.warning("⚠️ Add your `GEMINI_API_KEY` to the `.env` file and restart.")
    st.stop()

# Welcome message on first load
if not st.session_state.messages:
    st.info(
        "Namaste 🙏  I'm **Saathi**. I'm here to listen.\n\n"
        "Share what you're feeling — in English, Hindi, or Hinglish. "
        "There's no rush, no judgment. Just a safe space to talk."
    )

# Render chat history
for msg in st.session_state.messages:
    avatar = "🕊️" if msg["role"] == "assistant" else "🤍"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# Chat input
if user_input := st.chat_input("Share what's on your heart…"):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="🤍"):
        st.markdown(user_input)

    # Get and show assistant response
    with st.chat_message("assistant", avatar="🕊️"):
        with st.spinner("Saathi is here…"):
            try:
                reply = get_response(user_input)
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except requests.HTTPError as e:
                st.error(f"API error: {e.response.status_code} — {e.response.text}")
            except Exception as e:
                st.error(f"Something went wrong: {e}")
