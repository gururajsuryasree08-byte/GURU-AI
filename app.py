import os
import uuid
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
LOGO_PATH = Path(__file__).parent / "assets" / "guru_emblem.png"
st.set_page_config(page_title="GURU | Agentic AI", page_icon=str(LOGO_PATH), layout="wide")

# Local development uses .env. Hosted Streamlit deployments can inject the same
# values through their private Secrets settings instead.
try:
    host_secrets = dict(st.secrets)
except Exception:
    host_secrets = {}
for secret_name in ("GEMINI_API_KEY", "OPENAI_API_KEY", "GURU_PROVIDER", "GURU_PUBLIC_MODE",
                    "GEMINI_MODEL", "OPENAI_MODEL", "OLLAMA_MODEL", "OLLAMA_BASE_URL",
                    "GURU_MAX_STEPS", "GURU_SEARCH_LIMIT"):
    if not os.getenv(secret_name) and host_secrets.get(secret_name):
        os.environ[secret_name] = str(host_secrets[secret_name])

from guru.agent import GuruAgent
from guru.config import DEFAULT_PROVIDER
from guru.store import init_db, history, clear_history, notes, clear_notes, touch_public_session

init_db()
PUBLIC_MODE = os.getenv("GURU_PUBLIC_MODE", "false").strip().lower() in {"1", "true", "yes", "on"}
if PUBLIC_MODE:
    if "guru_owner_id" not in st.session_state:
        st.session_state.guru_owner_id = uuid.uuid4().hex
    owner_id = st.session_state.guru_owner_id
    touch_public_session(owner_id)
else:
    owner_id = "local"

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 1100px;}
.small {opacity:.72; font-size:.9rem;}
.brand h1 {margin:0; padding-top:.35rem; font-size:2rem;}
</style>
""", unsafe_allow_html=True)

with st.container(border=True):
    logo_column, title_column = st.columns([1, 8], gap="small")
    with logo_column:
        st.image(str(LOGO_PATH), width=72)
    with title_column:
        st.markdown('<div class="brand"><h1>GURU</h1><div class="small">Your goal-driven, tool-using AI workspace</div></div>', unsafe_allow_html=True)
st.caption("Plan • Research • Execute approved tools • Review")
if PUBLIC_MODE:
    st.info("Public demo: chats and notes are separated by browser session. They do not follow you to another browser or device; avoid sensitive information.")

with st.sidebar:
    st.subheader("Workspace")
    has_openai_key = bool(os.getenv("OPENAI_API_KEY"))
    has_gemini_key = bool(os.getenv("GEMINI_API_KEY"))
    provider_options = ["Local demo · Ollama"]
    if has_gemini_key:
        provider_options.append("Hosted free tier · Gemini")
    if has_openai_key:
        provider_options.append("Optional paid API · OpenAI")
    default_label = {
        "gemini": "Hosted free tier · Gemini",
        "openai": "Optional paid API · OpenAI",
    }.get(DEFAULT_PROVIDER, provider_options[0])
    if default_label not in provider_options:
        default_label = provider_options[0]
    selected_provider = st.selectbox("Inference provider", provider_options,
                                     index=provider_options.index(default_label))
    provider = "openai" if selected_provider.endswith("OpenAI") else (
        "gemini" if selected_provider.endswith("Gemini") else "ollama"
    )
    if provider == "ollama":
        st.info("Local demo mode: prompts and model inference stay on this computer. Web search uses the internet only when requested by the agent.")
    elif provider == "gemini":
        st.info("Gemini hosted free-tier mode: prompts are sent to Google. Free-tier limits and data terms apply; paid use requires separately enabling billing.")
    else:
        st.warning("Paid API mode: OpenAI API usage may incur charges. Your prompts are sent to OpenAI.")
    mode = st.selectbox("Agent mode", ["Auto", "Study", "Research", "Coding", "Planning"])
    st.caption("Auto selects an approach based on your task.")
    if st.button("Clear chat", use_container_width=True):
        clear_history(owner_id=owner_id)
        st.rerun()
    st.divider()
    st.subheader("Saved memory")
    saved = notes(owner_id=owner_id)
    if not saved:
        st.caption("No saved notes yet.")
    for n in saved[:8]:
        with st.expander(n["title"]):
            st.write(n["body"])
    if saved and st.button("Clear my saved notes", use_container_width=True):
        clear_notes(owner_id=owner_id)
        st.rerun()
    st.divider()
    if not has_gemini_key:
        st.caption("To use Gemini, add a Google AI Studio key to your private .env file; no local model download is needed.")
    if not has_openai_key:
        st.caption("OpenAI mode is optional. Add a key to your private .env file only if you choose paid API mode.")

if (st.session_state.get("guru_provider") != provider
        or st.session_state.get("guru_owner_id_for_agent") != owner_id):
    st.session_state.guru = GuruAgent(provider=provider, owner_id=owner_id)
    st.session_state.guru_provider = provider
    st.session_state.guru_owner_id_for_agent = owner_id

for item in history(30, owner_id=owner_id):
    with st.chat_message(item["role"]):
        st.markdown(item["content"])

prompt = st.chat_input("Tell GURU what you want to achieve…")
if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        status = st.status("GURU is planning your task…", expanded=True)
        try:
            answer, events = st.session_state.guru.run(prompt, mode=mode)
            for event in events:
                status.write(event)
            status.update(label="Finished reviewing the result", state="complete", expanded=False)
            st.markdown(answer)
        except Exception as exc:
            status.update(label="Task could not be completed", state="error")
            st.error(str(exc))

