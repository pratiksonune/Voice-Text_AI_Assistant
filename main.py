import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()


STT_SERVICE_URL = os.getenv("STT_SERVICE_URL")
LLM_SERVICE_URL = os.getenv("LLM_SERVICE_URL")
TTS_SERVICE_URL = os.getenv("TTS_SERVICE_URL")

# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Voice AI Assistant",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;800&family=Space+Mono&display=swap');
html, body, [class*="css"] {
    font-family: 'Space Mono', monospace;
    background-color: #050810;
    color: #e2e8f0;
}
.stApp {
    background: #050810;
}
h1, h2, h3 {
    font-family: 'Syne', sans-serif !important;
    font-weight: 800;
    letter-spacing: 0.05em;
}
.aria-header {
    text-align: center;
    padding: 2rem 0 1rem 0;
}
.aria-title {
    font-family: 'Syne', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    letter-spacing: 0.2em;
    background: linear-gradient(135deg, #00f5c4, #7c3aed);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.aria-subtitle {
    color: #4a5568;
    font-size: 0.8rem;
    letter-spacing: 0.3em;
    text-transform: uppercase;
    margin-top: 0.25rem;
}
.chat-bubble-user {
    background: linear-gradient(135deg, #1a2540, #0c1220);
    border: 1px solid #1a2540;
    border-radius: 12px 12px 4px 12px;
    padding: 1rem 1.25rem;
    margin: 0.5rem 0;
    color: #a0aec0;
    font-size: 0.85rem;
}
.chat-bubble-ai {
    background: linear-gradient(135deg, #0d1f1a, #0c1220);
    border: 1px solid #00f5c433;
    border-left: 3px solid #00f5c4;
    border-radius: 4px 12px 12px 12px;
    padding: 1rem 1.25rem;
    margin: 0.5rem 0;
    color: #e2e8f0;
    font-size: 0.85rem;
    line-height: 1.7;
}
.label-user {
    font-size: 0.65rem;
    color: #4a5568;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.label-ai {
    font-size: 0.65rem;
    color: #00f5c4;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    margin-bottom: 0.4rem;
}
.transcript-live {
    background: #0c1220;
    border: 1px dashed #00f5c455;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    font-size: 0.82rem;
    color: #00f5c4;
    margin: 0.5rem 0;
    letter-spacing: 0.03em;
    min-height: 2rem;
}
.divider {
    border: none;
    border-top: 1px solid #1a2540;
    margin: 1.5rem 0;
}
section[data-testid="stSidebar"] {
    background: #0c1220;
    border-right: 1px solid #1a2540;
}
section[data-testid="stSidebar"] .stSelectbox label,
section[data-testid="stSidebar"] .stSlider label,
section[data-testid="stSidebar"] p {
    color: #a0aec0 !important;
    font-size: 0.8rem;
}
.stTextArea textarea {
    background: #0c1220 !important;
    border: 1px solid #1a2540 !important;
    color: #e2e8f0 !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.85rem !important;
}
.stTextArea textarea:focus {
    border-color: #00f5c4 !important;
    box-shadow: 0 0 0 2px rgba(0,245,196,0.1) !important;
}
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #00f5c4, #00c49a) !important;
    color: #050810 !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Space Mono', monospace !important;
    font-weight: 700 !important;
    letter-spacing: 0.1em !important;
    padding: 0.6rem 1.5rem !important;
    font-size: 0.85rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #00c49a, #009d7c) !important;
    transform: translateY(-1px) !important;
}
.stTabs [data-baseweb="tab-list"] {
    background: #0c1220;
    border-bottom: 1px solid #1a2540;
    gap: 0;
}
.stTabs [data-baseweb="tab"] {
    color: #4a5568 !important;
    font-family: 'Space Mono', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.1em !important;
    padding: 0.75rem 1.5rem !important;
    border-radius: 0 !important;
}
.stTabs [aria-selected="true"] {
    color: #00f5c4 !important;
    border-bottom: 2px solid #00f5c4 !important;
    background: transparent !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state init ────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_audio_bytes" not in st.session_state:
    st.session_state.last_audio_bytes = None
if "pending_audio" not in st.session_state:
    st.session_state.pending_audio = None

# ── Header ────────────────────────────────────────────────────
st.markdown("""
<div class="aria-header">
    <div class="aria-title">TEXT/VOICE</div>
    <div class="aria-subtitle">Adaptive Response Intelligence Assistant</div>
</div>
""", unsafe_allow_html=True)
st.markdown('<hr class="divider">', unsafe_allow_html=True)

# ── Sidebar settings ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    st.markdown("**LLM**")
    max_tokens = st.slider("Max tokens", 50, 1024, 300, 50)
    temperature = st.slider("Temperature", 0.1, 2.0, 0.7, 0.05)
    st.markdown("---")
    st.markdown("**TTS Voice**")
    voice_options = {
        "Madhur (Hindi Male)": "hi-IN-MadhurNeural",
        "Swara (Hindi Female)": "hi-IN-SwaraNeural",
        "Jenny (English Female)": "en-US-JennyNeural",
        "Guy (English Male)": "en-US-GuyNeural",
        "Aria (English Female)": "en-US-AriaNeural",
        "Ryan (English Male)": "en-GB-RyanNeural",
    }
    selected_voice_label = st.selectbox("Voice", list(voice_options.keys()))
    voice = voice_options[selected_voice_label]
    rate = st.select_slider("Rate", ["-20%", "-10%", "-5%", "0%", "+5%", "+10%", "+20%"], value="-5%")
    pitch = st.select_slider("Pitch", ["-20Hz", "-10Hz", "-5Hz", "0Hz", "+5Hz", "+10Hz", "+20Hz"], value="-10Hz")
    st.markdown("---")
    auto_speak = st.toggle("Auto-speak response", value=True)
    st.markdown("---")
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.session_state.pending_audio = None
        st.rerun()


# ── Helper functions ──────────────────────────────────────────
def transcribe_audio(audio_bytes: bytes) -> str:
    files = {"audio": ("recording.wav", audio_bytes, "audio/wav")}
    resp = requests.post(f"{STT_SERVICE_URL}/transcribe", files=files, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    segments = data.get("segments", [])
    return " ".join(seg["text"].strip() for seg in segments).strip()

def generate_response(user_text: str) -> str:
    history_lines = []
    for msg in st.session_state.messages:
        role_label = "User" if msg["role"] == "user" else "ARIA"
        history_lines.append(f"{role_label}: {msg['content']}")
    history_lines.append(f"User: {user_text}")
    history_lines.append("ARIA:")
    prompt = "\n".join(history_lines)
    payload = {
        "prompt": prompt,
        "max_new_tokens": max_tokens,
        "temperature": temperature,
    }
    resp = requests.post(f"{LLM_SERVICE_URL}/generate", json=payload, timeout=120)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response") or data.get("text") or data.get("generated_text") or str(data)

def get_tts_audio(text: str) -> bytes:
    params = {
        "text": text,
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "volume": "+100%",
        "stream": "false",
    }
    resp = requests.get(f"{TTS_SERVICE_URL}/audio_stream", params=params, timeout=60)
    resp.raise_for_status()
    return resp.content

def render_messages():
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="label-user">You</div>
            <div class="chat-bubble-user">{msg["content"]}</div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="label-ai">▸ ARIA</div>
            <div class="chat-bubble-ai">{msg["content"]}</div>
            """, unsafe_allow_html=True)

def process_input(user_text: str):
    if not user_text.strip():
        st.warning("No input text detected.")
        return

    st.session_state.messages.append({"role": "user", "content": user_text})

    with st.status("Generating response...", expanded=False) as status_widget:
        try:
            ai_response = generate_response(user_text)
            status_widget.update(label="Response ready", state="complete")
        except Exception as e:
            st.error(f"LLM error: {e}")
            st.session_state.messages.pop()
            return

    st.session_state.messages.append({"role": "assistant", "content": ai_response})

    if auto_speak:
        with st.status("Synthesising speech...", expanded=False) as tts_status:
            try:
                audio_bytes = get_tts_audio(ai_response)
                tts_status.update(label="Audio ready", state="complete")
                st.session_state.pending_audio = audio_bytes
            except Exception as e:
                tts_status.update(label=f"TTS failed: {e}", state="error")
                st.session_state.pending_audio = None

    st.rerun()  # rerun AFTER storing audio in session state

render_messages()

if st.session_state.pending_audio:
    st.audio(st.session_state.pending_audio, format="audio/mpeg", autoplay=True)
    st.session_state.pending_audio = None

if st.session_state.messages:
    st.markdown('<hr class="divider">', unsafe_allow_html=True)

# Input tabs
tab_text, tab_audio = st.tabs(["⌨️  Text Input", "🎙️  Record Audio"])

# ── Text input tab ────────────────────────────────────────────
with tab_text:
    user_text = st.text_area(
        "Type your message",
        placeholder="Ask me anything...",
        label_visibility="collapsed",
        height=100,
        key="text_input",
    )
    if st.button("Send →", key="send_text"):
        if user_text.strip():
            process_input(user_text.strip())
        else:
            st.warning("Please enter a message.")

# ── Record audio tab ──────────────────────────────────────────
with tab_audio:
    from audio_recorder_streamlit import audio_recorder
    st.markdown(
        "<p style='color:#4a5568; font-size:0.8rem;'>"
        "Click the mic to start. Recording stops automatically after a <b style='color:#00f5c4'>2-second pause</b> "
        "and is sent to ARIA instantly."
        "</p>",
        unsafe_allow_html=True,
    )
    audio_bytes = audio_recorder(
        text="",
        recording_color="#00f5c4",
        neutral_color="#1a2540",
        icon_name="microphone",
        icon_size="2x",
        pause_threshold=2.0,
        sample_rate=16_000,
    )
    if audio_bytes and audio_bytes != st.session_state.last_audio_bytes:
        st.session_state.last_audio_bytes = audio_bytes
        with st.status("Transcribing your voice...", expanded=True) as stt_status:
            try:
                transcript = transcribe_audio(audio_bytes)
                stt_status.update(
                    label=f"You said: \"{transcript[:80]}{'...' if len(transcript) > 80 else ''}\"",
                    state="complete",
                    expanded=True,
                )
            except Exception as e:
                stt_status.update(label=f"STT error: {e}", state="error")
                st.stop()

        if transcript:
            st.markdown(
                f'<div class="transcript-live">Detected: <em>{transcript}</em></div>',
                unsafe_allow_html=True,
            )
            process_input(transcript)
        else:
            st.warning("No speech detected. Please try again.")

# ── Footer ────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; margin-top:3rem; color:#1a2540; font-size:0.7rem; letter-spacing:0.15em;">
    STT · WHISPER large-v3 &nbsp;|&nbsp; LLM · GEMMA 3-4B &nbsp;|&nbsp; TTS · EDGE-TTS
</div>
""", unsafe_allow_html=True)