"""
app.py  |  PaperMind Industrial — Ammar Industrial Corporation
Dark industrial theme. Structured product answers.
Run: streamlit run app.py
"""

import os
import uuid
import base64
import subprocess
import streamlit as st
from agent import init_agent

st.set_page_config(
    page_title="PaperMind · Ammar Industrial",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

LOGO_B64 = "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"

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS — Dark industrial theme, Ammar blue palette
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Share+Tech+Mono&family=Exo+2:wght@300;400;600;700&display=swap');

/* ── Root & body ── */
html, body, [class*="css"] {
    background-color: #080c10 !important;
    color: #d0d8e8 !important;
    font-family: 'Exo 2', sans-serif !important;
}

/* Kill Streamlit defaults */
.stApp { background-color: #080c10 !important; }
header[data-testid="stHeader"] { background: #080c10 !important; border-bottom: 1px solid #1a2a3a; }
.block-container { padding-top: 1rem !important; max-width: 1100px !important; }
footer { display: none !important; }
#MainMenu { display: none !important; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: #06090e !important;
    border-right: 1px solid #0d2040 !important;
    padding-top: 0 !important;
}
section[data-testid="stSidebar"] > div:first-child { padding-top: 0 !important; }

/* ── Sidebar nav items ── */
.nav-item {
    display: block;
    padding: 10px 16px;
    color: #8899aa;
    font-size: 0.78rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    font-weight: 600;
    cursor: pointer;
    border-left: 3px solid transparent;
    transition: all 0.2s;
    margin: 2px 0;
}
.nav-item:hover { color: #4a9eff; border-left-color: #4a9eff; background: #0d1a2a; }
.nav-item.active { color: #4a9eff; border-left-color: #4a9eff; background: #0d1a2a; }
.nav-section {
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    color: #3a5a7a;
    padding: 16px 16px 6px;
    text-transform: uppercase;
    font-weight: 700;
}

/* ── Inputs ── */
.stTextInput > div > div > input {
    background: #0d1520 !important;
    border: 1px solid #1a3050 !important;
    color: #d0d8e8 !important;
    border-radius: 6px !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 0.85rem !important;
}
.stTextInput > div > div > input:focus {
    border-color: #2060c0 !important;
    box-shadow: 0 0 0 2px rgba(32,96,192,0.25) !important;
}
.stTextInput label { color: #5a7a9a !important; font-size: 0.72rem !important; letter-spacing: 0.1em !important; text-transform: uppercase !important; }

/* ── Chat input ── */
.stChatInput > div {
    background: #0d1520 !important;
    border: 1px solid #1e4080 !important;
    border-radius: 8px !important;
}
.stChatInput textarea {
    background: transparent !important;
    color: #d0d8e8 !important;
    font-family: 'Exo 2', sans-serif !important;
}
.stChatInput button { background: #1a4a90 !important; border-radius: 6px !important; }
.stChatInput button:hover { background: #2060c0 !important; }

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    background: #0d1520 !important;
    border: 1px solid #1a2a3a !important;
    border-radius: 10px !important;
    margin-bottom: 12px !important;
    padding: 4px !important;
}
[data-testid="stChatMessage"][data-testid*="user"] {
    border-color: #1a3a60 !important;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1a3a70, #0d2050) !important;
    color: #7ab0ff !important;
    border: 1px solid #2060c0 !important;
    border-radius: 6px !important;
    font-family: 'Exo 2', sans-serif !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    font-weight: 600 !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #2050a0, #1a3a80) !important;
    border-color: #4a9eff !important;
    color: #ffffff !important;
}

/* ── File uploader ── */
[data-testid="stFileUploader"] {
    background: #0d1520 !important;
    border: 1px dashed #1a3050 !important;
    border-radius: 8px !important;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: #0d1520 !important;
    border: 1px solid #1a2a3a !important;
    border-radius: 6px !important;
    color: #5a8ab0 !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.08em !important;
}
.streamlit-expanderContent {
    background: #080c10 !important;
    border: 1px solid #1a2a3a !important;
    border-top: none !important;
}

/* ── Product card ── */
.product-card {
    background: linear-gradient(135deg, #0d1a2e 0%, #0a1525 100%);
    border: 1px solid #1a3a6a;
    border-radius: 10px;
    padding: 18px 22px;
    margin: 8px 0;
    position: relative;
    overflow: hidden;
}
.product-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
    background: linear-gradient(180deg, #2070ff, #0040a0);
}
.product-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 5px 0;
    border-bottom: 1px solid #0d1a2e;
}
.product-row:last-child { border-bottom: none; }
.product-label {
    font-size: 0.68rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #3a6a9a;
    font-weight: 700;
    min-width: 130px;
}
.product-value {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.9rem;
    color: #c0d8f8;
    text-align: right;
}
.product-value.price {
    color: #4aff9a;
    font-size: 1.05rem;
    font-weight: 700;
}
.product-value.code {
    color: #4a9eff;
}

/* ── Source badge ── */
.source-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: #0d1a2e;
    border: 1px solid #1a3a5a;
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 0.68rem;
    font-family: 'Share Tech Mono', monospace;
    color: #4a7aaa;
    margin: 3px 3px 3px 0;
}

/* ── Confidence meter ── */
.confidence-box {
    background: #0d1520;
    border: 1px solid #1a2a3a;
    border-radius: 8px;
    padding: 12px 16px;
    text-align: center;
    margin: 8px 0;
}
.confidence-label {
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #3a6a9a;
    margin-bottom: 4px;
}
.confidence-value {
    font-family: 'Rajdhani', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1;
}
.confidence-high { color: #4aff9a; }
.confidence-mid  { color: #ffcc44; }
.confidence-low  { color: #ff6644; }
.confidence-tag {
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-top: 2px;
}

/* ── Divider ── */
hr { border-color: #0d2040 !important; }

/* ── Spinner ── */
.stSpinner > div { border-top-color: #2060c0 !important; }

/* ── No results ── */
.no-result {
    background: #100d08;
    border: 1px solid #3a1a00;
    border-radius: 8px;
    padding: 16px 20px;
    color: #c07040;
    font-size: 0.85rem;
}

/* ── Example chips ── */
.ex-chip {
    display: inline-block;
    background: #0d1520;
    border: 1px solid #1a3050;
    border-radius: 4px;
    padding: 4px 10px;
    font-size: 0.72rem;
    color: #4a7aaa;
    margin: 3px 2px;
    font-family: 'Share Tech Mono', monospace;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def confidence_html(score: float) -> str:
    pct  = int(score * 100)
    cls  = "confidence-high" if pct >= 80 else ("confidence-mid" if pct >= 60 else "confidence-low")
    tag  = "HIGH RELEVANCE" if pct >= 80 else ("MODERATE" if pct >= 60 else "LOW")
    return f"""
    <div class="confidence-box">
        <div class="confidence-label">Confidence</div>
        <div class="confidence-value {cls}">{pct}%</div>
        <div class="confidence-tag {cls}">{tag}</div>
    </div>"""


def source_badges_html(sources: list) -> str:
    seen, html = set(), ""
    for s in sources:
        key = f"{s.get('source','')}::{s.get('page','')}"
        if key not in seen:
            html += (f'<span class="source-badge">'
                     f'📄 {s.get("source","?")} · p.{s.get("page","?")}'
                     f'</span>')
            seen.add(key)
    return html


def render_answer(answer: str, sources: list, faith: float):
    """Render a structured product answer card + confidence + sources."""
    # Try to detect if it's a structured product answer
    lines = [l.strip() for l in answer.strip().split("\n") if l.strip()]
    is_structured = any(":" in l and any(
        kw in l.upper() for kw in
        ["CODE", "PART", "CATEG", "PRICE", "RATE", "PACK", "SIZE", "BRAND",
         "COMPANY", "PRODUCT", "DISCOUNT", "SOURCE", "NOT FOUND", "SORRY"]
    ) for l in lines)

    if is_structured and "not found" not in answer.lower() and "could not" not in answer.lower():
        # Parse into rows
        rows_html = ""
        for line in lines:
            if ":" in line:
                parts = line.split(":", 1)
                label = parts[0].strip().lstrip("•*-# ").upper()
                value = parts[1].strip()
                if not label or not value:
                    continue
                # Highlight price/rate values in green, code in blue
                val_class = ""
                if any(k in label for k in ["PRICE", "RATE", "COST"]):
                    val_class = "price"
                elif any(k in label for k in ["CODE", "PART NO", "PART NUMBER"]):
                    val_class = "code"
                rows_html += f"""
                <div class="product-row">
                    <span class="product-label">{label}</span>
                    <span class="product-value {val_class}">{value}</span>
                </div>"""
        st.markdown(
            f'<div class="product-card">{rows_html}</div>',
            unsafe_allow_html=True
        )
    else:
        # Not-found / conversational answers
        if "not found" in answer.lower() or "could not" in answer.lower() or "sorry" in answer.lower():
            st.markdown(f'<div class="no-result">⚠️ {answer}</div>', unsafe_allow_html=True)
        else:
            # Plain conversational — standard markdown
            st.markdown(answer)

    # Sources
    if sources:
        st.markdown(source_badges_html(sources), unsafe_allow_html=True)

    # Confidence
    if faith is not None:
        st.markdown(confidence_html(faith), unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# CACHED AGENT
# ─────────────────────────────────────────────────────────────────────────────
@st.cache_resource
def load_agent(key: str):
    return init_agent(key)


# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
for k, v in {
    "messages": [], "thread_id": str(uuid.uuid4()), "agent_ready": False
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo
    st.markdown(
        f'<img src="data:image/png;base64,{LOGO_B64}" '
        f'style="width:100%;max-width:220px;padding:20px 16px 8px;display:block;">',
        unsafe_allow_html=True
    )
    st.markdown('<hr style="margin:8px 0;border-color:#0d2040;">', unsafe_allow_html=True)

    # Nav
    st.markdown('<div class="nav-section">Navigation</div>', unsafe_allow_html=True)
    st.markdown('<div class="nav-item active">📦 &nbsp;Catalogue Search</div>', unsafe_allow_html=True)
    st.markdown('<div class="nav-item">📂 &nbsp;Add Catalogue</div>', unsafe_allow_html=True)
    st.markdown('<div class="nav-item">🔧 &nbsp;System Settings</div>', unsafe_allow_html=True)
    st.markdown('<hr style="margin:8px 0;border-color:#0d2040;">', unsafe_allow_html=True)

    # API Key
    st.markdown('<div class="nav-section">API Integration</div>', unsafe_allow_html=True)
    st.markdown('<div style="padding:0 16px;">', unsafe_allow_html=True)

    groq_key = ""
    try:
        groq_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        pass

    if not groq_key:
        groq_key = st.text_input(
            "YOUR API KEY",
            type="password",
            placeholder="gsk_…",
            help="Get a free key at console.groq.com"
        )

    if groq_key and not st.session_state.agent_ready:
        with st.spinner("Connecting…"):
            try:
                st.session_state.app = load_agent(groq_key)
                st.session_state.agent_ready = True
                st.markdown(
                    '<div style="color:#4aff9a;font-size:0.75rem;padding:6px 0;letter-spacing:0.1em;">✓ CONNECTED</div>',
                    unsafe_allow_html=True
                )
            except Exception as e:
                st.error(str(e))

    if st.session_state.agent_ready:
        st.markdown(
            '<div style="color:#4aff9a;font-size:0.72rem;padding:4px 0;letter-spacing:0.1em;">● SYSTEM ONLINE</div>',
            unsafe_allow_html=True
        )

    st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<hr style="margin:8px 0;border-color:#0d2040;">', unsafe_allow_html=True)

    # Upload
    st.markdown('<div class="nav-section">Add New Catalogue</div>', unsafe_allow_html=True)
    st.markdown('<div style="padding:0 12px;">', unsafe_allow_html=True)
    uploaded = st.file_uploader("", type=["pdf"], label_visibility="collapsed")
    if uploaded and st.button("INGEST PDF", use_container_width=True):
        os.makedirs("./catalogues", exist_ok=True)
        with open(f"./catalogues/{uploaded.name}", "wb") as f:
            f.write(uploaded.getbuffer())
        with st.spinner("Processing…"):
            try:
                r = subprocess.run(
                    ["python", "ingest.py", "--folder", "./catalogues"],
                    capture_output=True, text=True, timeout=300
                )
                if r.returncode == 0:
                    st.cache_resource.clear()
                    st.session_state.agent_ready = False
                    st.success("Added! Reload page.")
                else:
                    st.error(r.stderr[-400:])
            except Exception as e:
                st.error(str(e))
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<hr style="margin:8px 0;border-color:#0d2040;">', unsafe_allow_html=True)

    # New conversation
    if st.button("↺  NEW CONVERSATION", use_container_width=True):
        st.session_state.messages  = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

    st.markdown(
        f'<div style="padding:12px 16px;font-size:0.6rem;color:#2a4a6a;font-family:monospace;">'
        f'SESSION · {st.session_state.thread_id[:12].upper()}</div>',
        unsafe_allow_html=True
    )


# ─────────────────────────────────────────────────────────────────────────────
# MAIN CONTENT
# ─────────────────────────────────────────────────────────────────────────────

# ── Hero header ──────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:32px 0 8px;">
    <div style="
        font-family:'Rajdhani',sans-serif;
        font-size:clamp(2rem, 5vw, 3.8rem);
        font-weight:700;
        line-height:1.05;
        letter-spacing:0.04em;
    ">
        <span style="
            background:linear-gradient(90deg, #2070ff 0%, #60a0ff 50%, #90c0ff 100%);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            background-clip:text;
        ">AMMAR</span>
        <span style="color:#8899aa;"> INDUSTRIAL</span><br>
        <span style="color:#556677;">CORPORATION</span>
    </div>
    <div style="
        color:#2a5a8a;
        font-size:0.72rem;
        letter-spacing:0.35em;
        text-transform:uppercase;
        margin-top:6px;
        font-family:'Share Tech Mono',monospace;
    ">Catalogue Intelligence System · Kolkata</div>
</div>
""", unsafe_allow_html=True)

# ── Thin blue divider ─────────────────────────────────────────────────────────
st.markdown("""
<div style="
    height:1px;
    background:linear-gradient(90deg,transparent,#1a5aaa,transparent);
    margin:4px auto 20px;
    max-width:600px;
"></div>
""", unsafe_allow_html=True)

# ── Example query chips (shown only when no messages) ─────────────────────────
if not st.session_state.messages:
    examples = [
        "Price of OTM 4 in 1/4 inch?",
        "Brass ball valve 1/2 inch sizes?",
        "Code for Olive Union 3/8 BSP?",
        "Double Gauge Oxygen Regulator price?",
        "All hose nipple male 3/4 inch?",
        "Grease nipple 1/4 BSP straight rate?",
    ]
    chips = "".join(f'<span class="ex-chip">{e}</span>' for e in examples)
    st.markdown(
        f'<div style="text-align:center;margin-bottom:16px;">{chips}</div>',
        unsafe_allow_html=True
    )

# ── Chat history ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            render_answer(
                msg["content"],
                msg.get("sources", []),
                msg.get("faithfulness")
            )
        else:
            st.markdown(msg["content"])

# ── Input ─────────────────────────────────────────────────────────────────────
if not st.session_state.agent_ready:
    st.markdown("""
    <div style="
        text-align:center;
        color:#2a5a8a;
        font-size:0.8rem;
        letter-spacing:0.15em;
        padding:20px;
        border:1px dashed #0d2a4a;
        border-radius:8px;
        font-family:'Share Tech Mono',monospace;
    ">← ENTER YOUR GROQ API KEY IN THE SIDEBAR TO ACTIVATE</div>
    """, unsafe_allow_html=True)
else:
    if prompt := st.chat_input("Ask about a product, code number, price, or specification…"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching catalogues…"):
                try:
                    config = {"configurable": {"thread_id": st.session_state.thread_id}}
                    result = st.session_state.app.invoke(
                        {"question": prompt},
                        config=config
                    )
                    answer  = result.get("answer", "No response generated.")
                    sources = result.get("sources", [])
                    faith   = result.get("faithfulness")
                    route   = result.get("route", "?")

                    render_answer(answer, sources, faith)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources,
                        "faithfulness": faith,
                    })

                    # Tiny trace line
                    with st.expander("⟩ trace", expanded=False):
                        st.markdown(
                            f'<span style="font-family:monospace;font-size:0.7rem;color:#2a5a8a;">'
                            f'route: {route} &nbsp;|&nbsp; faith: {faith:.2f if faith else "N/A"}'
                            f'</span>',
                            unsafe_allow_html=True
                        )

                except Exception as e:
                    err = f"System error: {e}"
                    st.markdown(f'<div class="no-result">⚠️ {err}</div>', unsafe_allow_html=True)
                    st.session_state.messages.append({
                        "role": "assistant", "content": err,
                        "sources": [], "faithfulness": None
                    })

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="
    text-align:center;
    margin-top:40px;
    padding:12px;
    font-size:0.62rem;
    color:#1a3050;
    letter-spacing:0.15em;
    text-transform:uppercase;
    font-family:'Share Tech Mono',monospace;
    border-top:1px solid #0d1a2a;
">
    Copyright © Ammar Industrial Corporation · Kolkata · ammarindustrial.com
</div>
""", unsafe_allow_html=True)
