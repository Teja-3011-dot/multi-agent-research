import streamlit as st
import time
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Research System",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=JetBrains+Mono:wght@300;400;500&display=swap');

/* ── Base ── */
html, body, [class*="css"] {
    font-family: 'JetBrains Mono', monospace;
    background-color: #0a0a0f;
    color: #e2e8f0;
}

.stApp {
    background: #0a0a0f;
}

/* ── Hide default Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1100px; }

/* ── Hero header ── */
.hero {
    text-align: center;
    padding: 3.5rem 0 2.5rem;
    position: relative;
}
.hero::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse 70% 60% at 50% 0%, rgba(99,102,241,.18) 0%, transparent 70%);
    pointer-events: none;
}
.hero-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: .75rem;
    font-weight: 400;
    letter-spacing: .25em;
    color: #6366f1;
    text-transform: uppercase;
    margin-bottom: .75rem;
}
.hero-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.2rem, 5vw, 3.6rem);
    font-weight: 800;
    line-height: 1.1;
    background: linear-gradient(135deg, #e2e8f0 30%, #6366f1 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 .75rem;
}
.hero-sub {
    font-size: .85rem;
    color: #64748b;
    letter-spacing: .04em;
}

/* ── Input card ── */
.input-card {
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-radius: 14px;
    padding: 2rem 2.5rem;
    margin: 2rem 0;
    position: relative;
    overflow: hidden;
}
.input-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #6366f1, transparent);
}

/* ── Streamlit text input override ── */
.stTextInput > div > div > input {
    background: #0d0d14 !important;
    border: 1px solid #2a2a3e !important;
    border-radius: 8px !important;
    color: #e2e8f0 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: .9rem !important;
    padding: .85rem 1.1rem !important;
    transition: border-color .2s;
}
.stTextInput > div > div > input:focus {
    border-color: #6366f1 !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,.15) !important;
}
.stTextInput > label {
    color: #94a3b8 !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: .78rem !important;
    letter-spacing: .08em;
}

/* ── Button ── */
.stButton > button {
    background: linear-gradient(135deg, #4f46e5, #6366f1) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 8px !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: .9rem !important;
    letter-spacing: .06em !important;
    padding: .75rem 2.5rem !important;
    cursor: pointer !important;
    transition: opacity .2s, transform .15s !important;
    width: 100% !important;
}
.stButton > button:hover {
    opacity: .88 !important;
    transform: translateY(-1px) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* ── Pipeline stepper ── */
.stepper {
    display: flex;
    flex-direction: column;
    gap: .5rem;
    margin: 1.5rem 0;
}
.step {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: .8rem 1.2rem;
    border-radius: 8px;
    background: #13131a;
    border: 1px solid #1e1e2e;
    font-size: .82rem;
    transition: all .3s;
}
.step.active {
    border-color: #6366f1;
    background: rgba(99,102,241,.08);
    box-shadow: 0 0 12px rgba(99,102,241,.12);
}
.step.done {
    border-color: #10b981;
    background: rgba(16,185,129,.06);
}
.step.idle { opacity: .4; }
.step-icon { font-size: 1.1rem; flex-shrink: 0; }
.step-text { font-family: 'JetBrains Mono', monospace; color: #cbd5e1; }
.step-badge {
    margin-left: auto;
    font-size: .68rem;
    padding: .2rem .6rem;
    border-radius: 20px;
    font-weight: 600;
    letter-spacing: .05em;
}
.badge-active  { background: rgba(99,102,241,.2);  color: #818cf8; }
.badge-done    { background: rgba(16,185,129,.2);  color: #34d399; }
.badge-idle    { background: rgba(100,116,139,.15); color: #64748b; }

/* ── Results section ── */
.section-header {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
    color: #6366f1;
    margin: 2.5rem 0 .75rem;
    display: flex;
    align-items: center;
    gap: .6rem;
}
.section-header::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, #1e1e2e, transparent);
}

.result-box {
    background: #0f0f18;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 1.5rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: .82rem;
    line-height: 1.75;
    color: #cbd5e1;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 340px;
    overflow-y: auto;
}
.result-box::-webkit-scrollbar { width: 4px; }
.result-box::-webkit-scrollbar-track { background: transparent; }
.result-box::-webkit-scrollbar-thumb { background: #2a2a3e; border-radius: 4px; }

/* ── Report box (full width, more height) ── */
.report-box {
    background: #0f0f18;
    border: 1px solid #2a2a3e;
    border-left: 3px solid #6366f1;
    border-radius: 10px;
    padding: 2rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: .84rem;
    line-height: 1.85;
    color: #e2e8f0;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 520px;
    overflow-y: auto;
}

/* ── Feedback / critic box ── */
.critic-box {
    background: #0f0f18;
    border: 1px solid #2a2a3e;
    border-left: 3px solid #f59e0b;
    border-radius: 10px;
    padding: 1.5rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: .82rem;
    line-height: 1.75;
    color: #fde68a;
    white-space: pre-wrap;
    word-break: break-word;
    max-height: 360px;
    overflow-y: auto;
}

/* ── Stat chips ── */
.stat-row {
    display: flex;
    gap: .75rem;
    flex-wrap: wrap;
    margin: 1rem 0 1.5rem;
}
.stat-chip {
    background: #13131a;
    border: 1px solid #1e1e2e;
    border-radius: 8px;
    padding: .55rem 1rem;
    font-size: .75rem;
    color: #94a3b8;
}
.stat-chip span { color: #e2e8f0; font-weight: 600; }

/* ── Error box ── */
.error-box {
    background: rgba(239,68,68,.07);
    border: 1px solid rgba(239,68,68,.25);
    border-radius: 10px;
    padding: 1.2rem 1.5rem;
    color: #fca5a5;
    font-size: .85rem;
    margin-top: 1rem;
}
</style>
""", unsafe_allow_html=True)


# ── Helper: render stepper ─────────────────────────────────────────────────
STEPS = [
    ("🔍", "Search Agent",    "Gathering recent & reliable information"),
    ("📄", "Reader Agent",    "Scraping top resources for deeper content"),
    ("✍️", "Writer Chain",    "Drafting the comprehensive report"),
    ("🧐", "Critic Chain",    "Reviewing and scoring the report"),
]

def render_stepper(active_step: int):
    """active_step: 0-indexed. -1 = all idle. 4 = all done."""
    html = '<div class="stepper">'
    for i, (icon, name, desc) in enumerate(STEPS):
        if i < active_step:
            cls, badge_cls, badge_txt = "done", "badge-done", "DONE"
        elif i == active_step:
            cls, badge_cls, badge_txt = "active", "badge-active", "RUNNING"
        else:
            cls, badge_cls, badge_txt = "idle", "badge-idle", "PENDING"
        html += f"""
        <div class="step {cls}">
          <span class="step-icon">{icon}</span>
          <span class="step-text"><b>STEP {i+1}</b> — {name}<br>
            <span style="color:#475569;font-size:.75rem">{desc}</span>
          </span>
          <span class="step-badge {badge_cls}">{badge_txt}</span>
        </div>"""
    html += '</div>'
    return html


# ── Session state init ─────────────────────────────────────────────────────
for key in ("results", "running", "error", "elapsed"):
    if key not in st.session_state:
        st.session_state[key] = None if key != "running" else False


# ── Hero ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <div class="hero-label">⬡ Multi-Agent Research System</div>
  <div class="hero-title">Deep Research,<br>Fully Automated.</div>
  <div class="hero-sub">Search → Scrape → Write → Critique — all in one pipeline</div>
</div>
""", unsafe_allow_html=True)


# ── Input card ────────────────────────────────────────────────────────────
st.markdown('<div class="input-card">', unsafe_allow_html=True)
topic = st.text_input(
    "RESEARCH TOPIC",
    placeholder="e.g. Advances in quantum computing 2025",
    label_visibility="visible",
)
run_btn = st.button("⚡  Run Research Pipeline", disabled=st.session_state.running)
st.markdown('</div>', unsafe_allow_html=True)


# ── Pipeline execution ────────────────────────────────────────────────────
if run_btn and topic.strip():
    st.session_state.running = True
    st.session_state.results = None
    st.session_state.error   = None

    stepper_slot = st.empty()
    status_slot  = st.empty()

    def set_step(n, msg):
        stepper_slot.markdown(render_stepper(n), unsafe_allow_html=True)
        status_slot.markdown(
            f'<p style="color:#64748b;font-size:.78rem;text-align:center">{msg}</p>',
            unsafe_allow_html=True)

    try:
        start = time.time()
        state = {}

        # ── Step 1: Search agent ──
        set_step(0, "🔍 Search agent gathering information…")
        search_agent  = build_search_agent()
        search_result = search_agent.invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })
        state["search_results"] = search_result["messages"][-1].content

        # ── Step 2: Reader agent ──
        set_step(1, "📄 Reader agent scraping top resources…")
        reader_agent  = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [("user",
                f"Based on the following search results about '{topic}',"
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{state['search_results'][:800]}"
            )]
        })
        state["scraped_content"] = reader_result["messages"][-1].content

        # ── Step 3: Writer chain ──
        set_step(2, "✍️ Writer drafting the report…")
        research_combined = (
            f"Search Results:\n{state['search_results']}\n\n"
            f"Detailed Scraped Content:\n{state['scraped_content']}"
        )
        state["report"] = writer_chain.invoke({
            "topic":    topic,
            "research": research_combined,
        })

        # ── Step 4: Critic chain ──
        set_step(3, "🧐 Critic reviewing the report…")
        state["feedback"] = critic_chain.invoke({
            "report": state["report"]
        })

        elapsed = round(time.time() - start, 1)
        stepper_slot.markdown(render_stepper(4), unsafe_allow_html=True)
        status_slot.markdown(
            f'<p style="color:#34d399;font-size:.78rem;text-align:center">✅ Pipeline complete in {elapsed}s</p>',
            unsafe_allow_html=True)

        st.session_state.results = state
        st.session_state.elapsed = elapsed

    except Exception as e:
        stepper_slot.markdown(render_stepper(-1), unsafe_allow_html=True)
        status_slot.empty()
        st.session_state.error = str(e)

    finally:
        st.session_state.running = False

elif run_btn and not topic.strip():
    st.warning("Please enter a research topic first.")


# ── Error display ─────────────────────────────────────────────────────────
if st.session_state.error:
    st.markdown(f'<div class="error-box">⚠️ <b>Pipeline Error:</b><br>{st.session_state.error}</div>',
                unsafe_allow_html=True)


# ── Results display ───────────────────────────────────────────────────────
if st.session_state.results:
    r = st.session_state.results

    # Stat chips
    search_len  = len(str(r.get("search_results", "")))
    scraped_len = len(str(r.get("scraped_content", "")))
    report_len  = len(str(r.get("report", "")))

    st.markdown(f"""
    <div class="stat-row">
      <div class="stat-chip">⏱ Time elapsed <span>{st.session_state.elapsed}s</span></div>
      <div class="stat-chip">🔍 Search output <span>{search_len:,} chars</span></div>
      <div class="stat-chip">📄 Scraped content <span>{scraped_len:,} chars</span></div>
      <div class="stat-chip">📝 Report length <span>{report_len:,} chars</span></div>
    </div>
    """, unsafe_allow_html=True)

    # Two-column layout for search + scraped
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        st.markdown('<div class="section-header">🔍 Search Results</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-box">{st.session_state.results.get("search_results","—")}</div>',
            unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-header">📄 Scraped Content</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="result-box">{st.session_state.results.get("scraped_content","—")}</div>',
            unsafe_allow_html=True)

    # Full-width report
    st.markdown('<div class="section-header">📝 Generated Report</div>', unsafe_allow_html=True)
    report_text = str(r.get("report", "—"))
    st.markdown(f'<div class="report-box">{report_text}</div>', unsafe_allow_html=True)

    # Download button
    st.download_button(
        label="⬇  Download Report (.txt)",
        data=report_text,
        file_name=f"research_{topic[:40].replace(' ','_')}.txt",
        mime="text/plain",
    )

    # Critic feedback
    st.markdown('<div class="section-header">🧐 Critic Feedback</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="critic-box">{st.session_state.results.get("feedback","—")}</div>',
        unsafe_allow_html=True)