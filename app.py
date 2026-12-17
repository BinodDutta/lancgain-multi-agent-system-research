import time
import streamlit as st
from SRC.agents.agent import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# --- Page Config ---
st.set_page_config(
    page_title="ResearchAI — Multi-Agent Intelligence",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Design System: Poppins + Matte Black & Purple CSS ---
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

    :root {
        --bg-canvas: #0B0B0E;
        --bg-surface: #13131A;
        --bg-elevated: #1A1A24;
        --border-subtle: rgba(168, 85, 247, 0.16);
        --border-hairline: rgba(255, 255, 255, 0.07);
        --purple-main: #9333EA;
        --purple-bright: #C084FC;
        --purple-deep: #6B21A8;
        --purple-glow: rgba(147, 51, 234, 0.28);
        --text-primary: #F4F4F5;
        --text-secondary: #A1A1AA;
        --text-muted: #71717A;
        --success: #34D399;
    }

    /* Global Font & Ambient Matte Canvas */
    html, body, [class*="css"], .stApp, button, input, textarea, select {
        font-family: 'Poppins', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }

    .stApp {
        background-color: var(--bg-canvas);
        background-image:
            radial-gradient(ellipse 80% 50% at 50% -15%, rgba(147, 51, 234, 0.18), transparent 65%),
            radial-gradient(ellipse 40% 35% at 95% 20%, rgba(107, 33, 168, 0.10), transparent 60%);
        color: var(--text-primary);
    }

    /* Hide default Streamlit header chrome for a cleaner executive look */
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 4rem;
        max-width: 1180px;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101016 0%, #0C0C10 100%);
        border-right: 1px solid var(--border-hairline);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 1.5rem;
    }
    .sidebar-logo {
        width: 34px;
        height: 34px;
        border-radius: 10px;
        background: linear-gradient(135deg, #9333EA, #581C87);
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        color: #FFFFFF;
        box-shadow: 0 0 18px var(--purple-glow);
    }
    .sidebar-title {
        font-weight: 600;
        font-size: 1.05rem;
        color: var(--text-primary);
        letter-spacing: -0.01em;
    }
    .sidebar-sub {
        font-size: 0.72rem;
        color: var(--text-muted);
    }

    .arch-step {
        display: flex;
        align-items: flex-start;
        gap: 12px;
        padding: 10px 12px;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid var(--border-hairline);
        margin-bottom: 8px;
        transition: all 0.2s ease;
    }
    .arch-step:hover {
        border-color: var(--border-subtle);
        background: rgba(147, 51, 234, 0.06);
        transform: translateX(2px);
    }
    .arch-num {
        min-width: 22px;
        height: 22px;
        border-radius: 6px;
        background: rgba(147, 51, 234, 0.18);
        color: var(--purple-bright);
        font-size: 0.72rem;
        font-weight: 600;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-top: 2px;
    }
    .arch-name {
        font-size: 0.84rem;
        font-weight: 500;
        color: var(--text-primary);
        line-height: 1.25;
    }
    .arch-desc {
        font-size: 0.73rem;
        color: var(--text-secondary);
        line-height: 1.35;
        margin-top: 2px;
    }

    /* Hero Section */
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 5px 12px;
        border-radius: 999px;
        background: rgba(147, 51, 234, 0.12);
        border: 1px solid rgba(192, 132, 252, 0.28);
        color: var(--purple-bright);
        font-size: 0.74rem;
        font-weight: 500;
        letter-spacing: 0.03em;
        margin-bottom: 0.85rem;
    }
    .hero-dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--purple-bright);
        box-shadow: 0 0 8px var(--purple-bright);
    }
    .hero-title {
        font-size: 2.35rem;
        font-weight: 700;
        line-height: 1.15;
        letter-spacing: -0.025em;
        margin: 0 0 0.5rem 0;
        background: linear-gradient(95deg, #FFFFFF 20%, #E9D5FF 65%, #A855F7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        font-weight: 400;
        color: var(--text-secondary);
        max-width: 680px;
        line-height: 1.6;
        margin-bottom: 1.6rem;
    }

    /* Search Form Card */
    div[data-testid="stForm"] {
        background: linear-gradient(180deg, rgba(24, 24, 34, 0.88), rgba(16, 16, 22, 0.95));
        border: 1px solid var(--border-subtle);
        border-radius: 16px;
        padding: 1.35rem 1.4rem 1.25rem 1.4rem;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }

    /* Text Input */
    div[data-testid="stTextInput"] input {
        background-color: #0D0D12 !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 11px !important;
        color: #F4F4F5 !important;
        padding: 0.72rem 1rem !important;
        font-size: 0.95rem !important;
        transition: all 0.2s ease !important;
    }
    div[data-testid="stTextInput"] input:focus {
        border-color: var(--purple-main) !important;
        box-shadow: 0 0 0 3px rgba(147, 51, 234, 0.22) !important;
    }
    div[data-testid="stTextInput"] label {
        font-size: 0.82rem !important;
        font-weight: 500 !important;
        color: var(--text-secondary) !important;
        margin-bottom: 0.35rem !important;
    }

    /* Buttons */
    div.stFormSubmitButton > button[kind="primary"],
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #9333EA 0%, #7E22CE 100%) !important;
        border: 1px solid rgba(192, 132, 252, 0.45) !important;
        border-radius: 11px !important;
        color: #FFFFFF !important;
        font-weight: 500 !important;
        font-size: 0.92rem !important;
        padding: 0.62rem 1.4rem !important;
        box-shadow: 0 4px 18px rgba(147, 51, 234, 0.35) !important;
        transition: all 0.22s ease !important;
        width: 100%;
    }
    div.stFormSubmitButton > button[kind="primary"]:hover,
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-1px) !important;
        background: linear-gradient(135deg, #A855F7 0%, #9333EA 100%) !important;
        box-shadow: 0 6px 26px rgba(168, 85, 247, 0.50) !important;
    }

    /* Secondary / Download Buttons */
    div.stButton > button:not([kind="primary"]),
    div.stDownloadButton > button {
        background-color: var(--bg-elevated) !important;
        border: 1px solid var(--border-hairline) !important;
        border-radius: 10px !important;
        color: var(--text-primary) !important;
        font-weight: 500 !important;
        font-size: 0.84rem !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button:not([kind="primary"]):hover,
    div.stDownloadButton > button:hover {
        border-color: var(--purple-bright) !important;
        background-color: rgba(147, 51, 234, 0.14) !important;
        color: #FFFFFF !important;
    }

    /* Dynamic Pipeline Stepper */
    @keyframes pulse-ring {
        0% { box-shadow: 0 0 0 0 rgba(192, 132, 252, 0.7); }
        70% { box-shadow: 0 0 0 9px rgba(192, 132, 252, 0); }
        100% { box-shadow: 0 0 0 0 rgba(192, 132, 252, 0); }
    }
    .stepper-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin: 1.4rem 0 1rem 0;
    }
    .step-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 12px;
        padding: 14px 15px;
        transition: all 0.25s ease;
    }
    .step-card.running {
        border-color: rgba(192, 132, 252, 0.65);
        background: linear-gradient(145deg, rgba(147, 51, 234, 0.16), rgba(19, 19, 26, 0.95));
        box-shadow: 0 0 24px rgba(147, 51, 234, 0.20);
    }
    .step-card.done {
        border-color: rgba(52, 211, 153, 0.30);
        background: linear-gradient(145deg, rgba(52, 211, 153, 0.06), rgba(19, 19, 26, 0.95));
    }
    .step-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 8px;
    }
    .step-index {
        font-size: 0.70rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--text-muted);
    }
    .step-card.running .step-index { color: var(--purple-bright); }
    .step-card.done .step-index { color: var(--success); }

    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #3F3F46;
    }
    .step-card.running .status-dot {
        background: var(--purple-bright);
        animation: pulse-ring 1.5s infinite;
    }
    .step-card.done .status-dot {
        background: var(--success);
        box-shadow: 0 0 8px rgba(52, 211, 153, 0.6);
    }
    .step-label {
        font-size: 0.90rem;
        font-weight: 600;
        color: var(--text-primary);
    }
    .step-meta {
        font-size: 0.74rem;
        color: var(--text-secondary);
        margin-top: 2px;
    }

    /* Metric KPI Row */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
        margin: 0.6rem 0 1.4rem 0;
    }
    .kpi-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 12px;
        padding: 14px 18px;
    }
    .kpi-label {
        font-size: 0.73rem;
        font-weight: 500;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-value {
        font-size: 1.35rem;
        font-weight: 600;
        color: var(--text-primary);
        margin-top: 3px;
    }
    .kpi-accent {
        color: var(--purple-bright);
    }

    /* Styled Tabs */
    button[data-baseweb="tab"] {
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        color: var(--text-secondary) !important;
        padding: 0.65rem 1.1rem !important;
        transition: color 0.2s ease !important;
    }
    button[data-baseweb="tab"]:hover {
        color: var(--text-primary) !important;
    }
   button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--purple-bright) !important;
    border-bottom: 2px solid var(--purple-main) !important;
    }
    div[data-baseweb="tab-highlight"] {
    display: none !important;
}
    div[data-baseweb="tab-border"] {
        background-color: var(--border-hairline) !important;
    }

    /* Content Reading Card */
    .content-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-hairline);
        border-radius: 14px;
        padding: 1.8rem 2rem;
        margin-top: 0.8rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        line-height: 1.72;
    }

    /* Text Area */
    textarea {
        background-color: #0D0D12 !important;
        border: 1px solid var(--border-hairline) !important;
        border-radius: 10px !important;
        color: #E4E4E7 !important;
        font-size: 0.85rem !important;
        line-height: 1.55 !important;
    }

    /* Dividers */
    hr {
        border-color: var(--border-hairline) !important;
        margin: 1.6rem 0 !important;
    }

    /* Responsive fallback for smaller screens */
    @media (max-width: 900px) {
        .stepper-grid, .kpi-grid {
            grid-template-columns: repeat(2, 1fr);
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_stepper(placeholder, statuses: list[str]):
    steps = [
        ("Step 01", "Search Agent", "Discovering sources"),
        ("Step 02", "Reader Agent", "Scraping deep content"),
        ("Step 03", "Writer Chain", "Synthesizing report"),
        ("Step 04", "Critic Chain", "Auditing quality"),
    ]
    labels_map = {
        "pending": "Waiting",
        "running": "In progress…",
        "done": "Completed",
    }
    cards_html = ""
    for (idx, name, desc), st_state in zip(steps, statuses):
        meta = labels_map.get(st_state, desc) if st_state != "pending" else desc
        cards_html += (
            f'<div class="step-card {st_state}">'
            f'<div class="step-top">'
            f'<span class="step-index">{idx}</span>'
            f'<span class="status-dot"></span>'
            f'</div>'
            f'<div class="step-label">{name}</div>'
            f'<div class="step-meta">{meta}</div>'
            f'</div>'
        )
    placeholder.markdown(
        f'<div class="stepper-grid">{cards_html}</div>',
        unsafe_allow_html=True,
    )


# --- Session State Init ---
if "result_state" not in st.session_state:
    st.session_state.result_state = None
if "last_topic" not in st.session_state:
    st.session_state.last_topic = ""
if "run_duration" not in st.session_state:
    st.session_state.run_duration = 0.0

# --- Sidebar ---
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-logo">✦</div>
            <div>
                <div class="sidebar-title">ResearchAI</div>
                <div class="sidebar-sub">Multi-Agent Intelligence</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        "<div style='font-size:0.72rem;font-weight:600;color:#71717A;"
        "text-transform:uppercase;letter-spacing:0.06em;margin-bottom:10px;'>"
        "Agent Architecture</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="arch-step">
            <div class="arch-num">1</div>
            <div>
                <div class="arch-name">Search Agent</div>
                <div class="arch-desc">Finds recent, reliable web sources.</div>
            </div>
        </div>
        <div class="arch-step">
            <div class="arch-num">2</div>
            <div>
                <div class="arch-name">Reader Agent</div>
                <div class="arch-desc">Selects the best URL & scrapes full context.</div>
            </div>
        </div>
        <div class="arch-step">
            <div class="arch-num">3</div>
            <div>
                <div class="arch-name">Writer Chain</div>
                <div class="arch-desc">Drafts a structured, cited report.</div>
            </div>
        </div>
        <div class="arch-step">
            <div class="arch-num">4</div>
            <div>
                <div class="arch-name">Critic Chain</div>
                <div class="arch-desc">Audits accuracy & provides feedback.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)

    if st.button("Clear Workspace", use_container_width=True):
        st.session_state.result_state = None
        st.session_state.last_topic = ""
        st.session_state.run_duration = 0.0
        st.rerun()

# --- Hero Header ---
st.markdown(
    """
    <div class="hero-badge"><span class="hero-dot"></span> AUTONOMOUS 4-AGENT PIPELINE</div>
    <h1 class="hero-title">Multi-Agent Research Assistant</h1>
    <p class="hero-subtitle">
        Enter any topic to orchestrate web discovery, deep content scraping,
        structured synthesis, and automated critic review in one unified workflow.
    </p>
    """,
    unsafe_allow_html=True,
)

# --- Input Form ---
with st.form("research_form", border=False):
    col_input, col_btn = st.columns([4.2, 1.15], vertical_alignment="bottom")
    with col_input:
        topic = st.text_input(
            "Research Topic",
            placeholder="e.g., Hybrid Quantum-Classical Neural Networks for medical imaging",
        )
    with col_btn:
        submitted = st.form_submit_button("Run Pipeline ✦", type="primary")

# Placeholder for dynamic stepper
stepper_placeholder = st.empty()

# --- Pipeline Execution ---
if submitted:
    if not topic.strip():
        st.warning("Please enter a research topic to launch the pipeline.")
    else:
        state = {}
        start_time = time.time()
        try:
            # STEP 1: Search Agent
            render_stepper(stepper_placeholder, ["running", "pending", "pending", "pending"])
            search_agent = build_search_agent()
            search_result = search_agent.invoke({
                "messages": [
                    ("user", f"Find the recent, reliable and detailed information about: {topic}")
                ]
            })
            state["search_results"] = search_result["messages"][-1].content

            # STEP 2: Reader Agent
            render_stepper(stepper_placeholder, ["done", "running", "pending", "pending"])
            reader_agent = build_reader_agent()
            reader_result = reader_agent.invoke({
                "messages": [
                    (
                        "user",
                        f'Based on the following search results about "{topic}", '
                        f"pick the most relevant URL and Scrape it for deeper content.\n\n"
                        f"Search Results:\n{state['search_results']}",
                    )
                ]
            })
            state["scraped_content"] = reader_result["messages"][-1].content

            # STEP 3: Writer Chain
            render_stepper(stepper_placeholder, ["done", "done", "running", "pending"])
            research_combined = (
                f"SEARCH RESULTS:\n{state['search_results']}\n\n"
                f"DETAILED SCRAPED CONTENT:\n{state['scraped_content']}"
            )
            state["report"] = writer_chain.invoke({
                "topic": topic,
                "research": research_combined,
            })

            # STEP 4: Critic Chain
            render_stepper(stepper_placeholder, ["done", "done", "done", "running"])
            state["feedback"] = critic_chain.invoke({
                "report": state["report"]
            })

            # All complete
            render_stepper(stepper_placeholder, ["done", "done", "done", "done"])
            st.session_state.run_duration = round(time.time() - start_time, 1)
            st.session_state.result_state = state
            st.session_state.last_topic = topic

        except Exception as e:
            st.error(f"Pipeline encountered an error: {e}")

# --- Display Results ---
if st.session_state.result_state:
    res = st.session_state.result_state
    if not submitted:
        render_stepper(stepper_placeholder, ["done", "done", "done", "done"])

    report_text = str(res["report"])
    word_count = len(report_text.split())

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card">
                <div class="kpi-label">Pipeline Status</div>
                <div class="kpi-value" style="color:#34D399;">Completed</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Report Length</div>
                <div class="kpi-value">{word_count:,} <span style="font-size:0.85rem;color:#71717A;font-weight:400;">words</span></div>
            </div>
            <div class="kpi-card">
                <div class="kpi-label">Execution Time</div>
                <div class="kpi-value kpi-accent">{st.session_state.run_duration}s</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    head_col, dl_col = st.columns([3.8, 1.2], vertical_alignment="center")
    with head_col:
        st.markdown(
            f"<h3 style='margin:0;font-weight:600;color:#F4F4F5;'>"
            f"Research Dossier: <span style='color:#C084FC;'>{st.session_state.last_topic}</span></h3>",
            unsafe_allow_html=True,
        )
    with dl_col:
        st.download_button(
            label="↓ Export Report (.md)",
            data=report_text,
            file_name=f"{st.session_state.last_topic.lower().replace(' ', '_')}_report.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    tab_report, tab_critic, tab_search, tab_scraped = st.tabs([
        "Final Report",
        "Critic Review",
        "Search Sources",
        "Scraped Context",
    ])

    with tab_report:
        with st.container(border=True):
            st.markdown(report_text)

    with tab_critic:
        with st.container(border=True):
            st.markdown(str(res["feedback"]))

    with tab_search:
        with st.container(border=True):
            st.markdown(str(res["search_results"]))

    with tab_scraped:
        st.text_area(
            "Raw Scraped Content",
            value=str(res["scraped_content"]),
            height=420,
            label_visibility="collapsed",
        )