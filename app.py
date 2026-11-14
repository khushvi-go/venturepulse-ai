"""
VenturePulse AI — Autonomous Startup & Market Validator
Main Streamlit Application.
Bright, engaging & professional Light-Mode UI inspired by Stripe and Linear.
"""

import sys
import os
import time
from datetime import datetime

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from config import (
    APP_NAME,
    APP_SUBTITLE,
    APP_DESCRIPTION,
    PROVIDERS,
    DEFAULT_PROVIDER,
    get_api_key
)
from ui.styles import get_custom_css
from ui.presets import PRESETS
from agents.orchestrator import VenturePulseOrchestrator


# -----------------------------------------------------------------------------
# Streamlit Page Configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title=f"{APP_NAME} — {APP_SUBTITLE}",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject modern, professional light theme SaaS styling
st.markdown(get_custom_css(), unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Session State Initialization
# -----------------------------------------------------------------------------
if "idea_input" not in st.session_state:
    st.session_state["idea_input"] = ""
if "location_input" not in st.session_state:
    st.session_state["location_input"] = ""
if "results" not in st.session_state:
    st.session_state["results"] = None
if "agent_status" not in st.session_state:
    st.session_state["agent_status"] = {
        1: "idle",  # Market Research
        2: "idle",  # Competitor Intelligence
        3: "idle"   # Venture Strategist
    }


def load_preset(preset: dict):
    """Callback to populate inputs when preset is clicked."""
    st.session_state["idea_input"] = preset["idea"]
    st.session_state["location_input"] = preset["location"]


# -----------------------------------------------------------------------------
# Sidebar: Engine Configuration & Presets
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 8px;">
            <span style="font-size: 1.8rem;">⚡</span>
            <div>
                <h2 style="margin: 0; font-size: 1.35rem; font-weight: 800; color: #0F172A; letter-spacing: -0.02em;">VenturePulse AI</h2>
                <span style="font-size: 0.72rem; color: #4F46E5; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em;">Multi-Agent Engine</span>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # LLM Provider Configuration
    st.markdown("### ⚙️ LLM Provider & Key")
    provider_key = st.radio(
        "Choose AI Engine:",
        options=["gemini", "groq"],
        format_func=lambda x: "Google Gemini 3.8 (Recommended)" if x == "gemini" else "Groq Cloud (GPT-OSS)",
        index=0 if DEFAULT_PROVIDER == "gemini" else 1
    )

    prov_meta = PROVIDERS[provider_key]

    # Model Selection (gemini-3.8-flash or openai/gpt-oss-120b)
    selected_model = st.selectbox(
        "Model Tier:",
        options=prov_meta["models"],
        index=0
    )

    # API Key Input & Verification
    env_key = get_api_key(provider_key)
    has_env_key = bool(env_key)

    key_placeholder = "Loaded from .env" if has_env_key else f"Enter {prov_meta['env_var']}"
    sidebar_api_key = st.text_input(
        f"{prov_meta['name']} API Key:",
        type="password",
        placeholder=key_placeholder,
        help=f"Loaded automatically from .env if set. You can also paste your personal key here."
    )

    active_api_key = sidebar_api_key.strip() if sidebar_api_key.strip() else env_key

    if active_api_key:
        st.markdown("""
            <div style="margin-top: 5px; display: inline-flex; align-items: center; gap: 6px; padding: 4px 11px; background: #ECFDF5; border: 1px solid #A7F3D0; border-radius: 9999px;">
                <span style="color: #10B981; font-size: 0.75rem; font-weight: 700;">🟢 KEY ACTIVE & READY</span>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div style="margin-top: 5px; display: inline-flex; align-items: center; gap: 6px; padding: 4px 11px; background: #FEF2F2; border: 1px solid #FECACA; border-radius: 9999px;">
                <span style="color: #EF4444; font-size: 0.75rem; font-weight: 700;">🟡 API KEY REQUIRED</span>
            </div>
            <div style="font-size: 0.75rem; margin-top: 5px; color: #64748B;">
                Get a key at: <a href="{prov_meta['key_url']}" target="_blank" style="color: #2563EB; font-weight: 600;">{prov_meta['name']} Console</a>
            </div>
        """, unsafe_allow_html=True)

    demo_mode_toggle = st.toggle(
        "⚡ Interactive Demo Mode",
        value=False if active_api_key else True,
        help="Allows testing the app with live DuckDuckGo web search even without entering an API key."
    )
    if demo_mode_toggle and not active_api_key:
        st.caption("ℹ️ Demo mode active: Live DuckDuckGo web search will run with structured reasoning.")

    st.markdown("---")

    # One-Click Startup Presets
    st.markdown("### 💡 One-Click Presets")
    st.caption("Click any preset to test VenturePulse immediately:")

    for p in PRESETS:
        btn_label = f"{p['title']}"
        if st.button(btn_label, key=f"btn_{p['title']}", use_container_width=True):
            load_preset(p)
            st.rerun()

    st.markdown("---")

    # Fleet Status Indicators
    st.markdown("### 🤖 Agent Fleet Status")
    
    agent_badges = {
        "idle": ("⚪", "Idle", "#64748B"),
        "running": ("🔄", "Executing", "#2563EB"),
        "done": ("✅", "Complete", "#10B981")
    }

    agents_info = [
        (1, "Market Research Agent", "DuckDuckGo Trends & Pain Points"),
        (2, "Competitor Intelligence", "3 Real Players, Pricing & Flaws"),
        (3, "Venture Strategist", "Score (1-10), Matrix & MVP Plan")
    ]

    for aid, aname, adesc in agents_info:
        st_state = st.session_state["agent_status"].get(aid, "idle")
        icon, label, color = agent_badges.get(st_state, agent_badges["idle"])
        box_class = "agent-status-box agent-done" if st_state == "done" else "agent-status-box"
        st.markdown(f"""
            <div class="{box_class}">
                <div>
                    <div class="agent-name">{icon} {aname}</div>
                    <div style="font-size: 0.72rem; color: #64748B;">{adesc}</div>
                </div>
                <span style="font-size: 0.75rem; font-weight: 700; color: {color};">{label}</span>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑️ Reset Session", use_container_width=True):
        st.session_state["results"] = None
        st.session_state["agent_status"] = {1: "idle", 2: "idle", 3: "idle"}
        st.rerun()


# -----------------------------------------------------------------------------
# Main Hero Header (With Generous Top Padding & Clean Wrapping - No Cutoff)
# -----------------------------------------------------------------------------
st.markdown("""
    <div class="badge-row-container">
        <span class="badge-pill badge-live">● Live Web Search (DDGS)</span>
        <span class="badge-pill badge-agent">3 Specialized Agents</span>
        <span class="badge-pill badge-agent">Gemini 3.8 Flash / Groq</span>
    </div>
""", unsafe_allow_html=True)

st.markdown(f'<div class="hero-title">{APP_NAME}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="hero-subtitle">{APP_DESCRIPTION}</div>', unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# Input Section - Elevated White Card
# -----------------------------------------------------------------------------
st.markdown("""
    <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 14px; padding: 1.5rem; margin-bottom: 1.5rem; box-shadow: 0 1px 3px 0 rgba(15, 23, 42, 0.04);">
""", unsafe_allow_html=True)

input_col1, input_col2 = st.columns([3, 1.2])

with input_col1:
    user_idea = st.text_area(
        "💡 Enter Startup or Business Idea:",
        value=st.session_state["idea_input"],
        height=100,
        placeholder="e.g. AI-powered micro-SaaS that monitors domain reputation, auto-rotates sending inboxes, and rewrites cold emails to guarantee 99% inbox placement..."
    )

with input_col2:
    user_location = st.text_input(
        "📍 Target Market / Location (Optional):",
        value=st.session_state["location_input"],
        placeholder="e.g. Global, North America, US & EU, India..."
    )
    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
    launch_btn = st.button("🚀 Launch AI Agents", use_container_width=True, type="primary")

st.markdown("</div>", unsafe_allow_html=True)


# Update session state text inputs
st.session_state["idea_input"] = user_idea
st.session_state["location_input"] = user_location


# -----------------------------------------------------------------------------
# Execution Workflow
# -----------------------------------------------------------------------------
if launch_btn:
    if not user_idea or not user_idea.strip():
        st.warning("⚠️ Please provide a startup or business idea (or click a Preset in the sidebar) to begin.")
        st.stop()

    is_sim_mode = bool(demo_mode_toggle and not active_api_key)
    if not active_api_key and not demo_mode_toggle:
        st.error(
            f"🔑 Missing API Key for {prov_meta['name']}. "
            f"Please enter your key in the left sidebar, set {prov_meta['env_var']} in .env, or enable 'Interactive Demo Mode'."
        )
        st.stop()

    # Reset agent statuses
    st.session_state["agent_status"] = {1: "running", 2: "idle", 3: "idle"}
    st.session_state["results"] = None

    # Status Container
    status_label = "⚡ VenturePulse Fleet Launching (Demo Mode)..." if is_sim_mode else "⚡ VenturePulse Autonomous Fleet Launching..."
    with st.status(status_label, expanded=True) as status_box:
        
        # Instantiate Orchestrator
        orchestrator = VenturePulseOrchestrator(
            provider=provider_key,
            model=selected_model,
            api_key=active_api_key,
            simulation_mode=is_sim_mode
        )

        log_placeholder = st.empty()
        logs_list = []

        def append_log(agent_num: int, message: str):
            timestamp = datetime.now().strftime("%H:%M:%S")
            logs_list.append(f"`[{timestamp}]` {message}")
            log_placeholder.markdown("\n\n".join(logs_list[-7:]))

        def on_step_start(agent_idx: int, agent_name: str, desc: str):
            st.session_state["agent_status"][agent_idx] = "running"
            status_box.update(label=f"🤖 Agent {agent_idx}/3 [{agent_name}] running: {desc}", state="running")
            append_log(agent_idx, f"**Started Agent {agent_idx} ({agent_name})**: {desc}")

        def on_step_progress(agent_idx: int, msg: str):
            append_log(agent_idx, msg)

        def on_step_complete(agent_idx: int, agent_name: str, result: dict):
            st.session_state["agent_status"][agent_idx] = "done"
            append_log(agent_idx, f"✨ **Agent {agent_idx} ({agent_name}) completed successfully.**")

        try:
            results = orchestrator.execute_pipeline(
                idea=user_idea.strip(),
                location=user_location.strip() if user_location else None,
                on_step_start=on_step_start,
                on_step_progress=on_step_progress,
                on_step_complete=on_step_complete
            )

            st.session_state["results"] = results
            status_box.update(
                label="✅ All 3 AI Agents Finished Execution Successfully!",
                state="complete",
                expanded=False
            )

        except Exception as e:
            status_box.update(label=f"❌ Execution Error: {str(e)}", state="error", expanded=True)
            st.error(f"Error during agent pipeline execution: {str(e)}")
            st.stop()


# -----------------------------------------------------------------------------
# Results Presentation
# -----------------------------------------------------------------------------
results = st.session_state.get("results")

if results:
    st.markdown("---")
    
    # Top Action Bar with Download Button & Metadata
    top_col1, top_col2 = st.columns([3, 1.2])
    with top_col1:
        st.markdown(f"""
            <div style="display: flex; align-items: baseline; gap: 12px;">
                <h3 style="margin: 0; color: #0F172A; font-weight: 800;">📈 Validation Intelligence Dossier</h3>
                <span style="color: #64748B; font-size: 0.82rem;">Generated: {results['timestamp']}</span>
            </div>
        """, unsafe_allow_html=True)
    with top_col2:
        clean_filename = f"venturepulse_report_{int(time.time())}.md"
        st.download_button(
            label="📥 Download Report (.md)",
            data=results["master_markdown"],
            file_name=clean_filename,
            mime="text/markdown",
            use_container_width=True
        )

    metrics = results.get("metrics", {})
    score = metrics.get("market_opportunity_score", 8.4)
    verdict = metrics.get("score_verdict", "Strong Market Opportunity")

    # High-Impact Metrics Row
    m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
    with m_col1:
        st.metric(
            label="Opportunity Score",
            value=f"{score} / 10",
            delta=verdict
        )
    with m_col2:
        st.metric(
            label="Demand & Timing",
            value=f"{metrics.get('demand_score', '8.8')} / 10",
            delta="Accelerating"
        )
    with m_col3:
        st.metric(
            label="Defensive Moat",
            value=f"{metrics.get('moat_score', '7.5')} / 10",
            delta="Viable Wedge"
        )
    with m_col4:
        st.metric(
            label="Monetization",
            value=f"{metrics.get('monetization_score', '8.5')} / 10",
            delta="High LTV"
        )
    with m_col5:
        st.metric(
            label="MVP Time-to-Market",
            value=metrics.get("mvp_time_to_market", "6-8 Weeks"),
            delta="Fast Launch"
        )

    st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

    # Core Value Prop Highlight Card (Elevated SaaS Card with Indigo/Royal Blue Accents)
    one_liner = metrics.get("one_line_value_prop")
    if one_liner:
        st.markdown(f"""
            <div class="glass-card-accent">
                <div style="font-size: 0.78rem; font-weight: 800; color: #4F46E5; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 6px;">
                    🎯 Synthesized Value Proposition
                </div>
                <div style="font-size: 1.15rem; font-weight: 600; color: #0F172A; line-height: 1.5;">
                    "{one_liner}"
                </div>
            </div>
        """, unsafe_allow_html=True)

    # Tabbed Interface for Output
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Tab 1: Executive Summary & Score",
        "⚔️ Tab 2: Competitor Matrix",
        "🚀 Tab 3: Full Strategy & MVP Roadmap",
        "🌐 Live Web Sources"
    ])

    # -------------------------------------------------------------------------
    # TAB 1: Executive Summary & Score
    # -------------------------------------------------------------------------
    with tab1:
        st.markdown("### 🏛️ Executive Summary & Market Findings")
        mr_report = results["market_research"].get("report", "")
        st.markdown(mr_report)

    # -------------------------------------------------------------------------
    # TAB 2: Competitor Matrix
    # -------------------------------------------------------------------------
    with tab2:
        st.markdown("### 🕵️ Competitor Intelligence & Landscape Analysis")
        comp_report = results["competitor_analysis"].get("report", "")
        st.markdown(comp_report)

    # -------------------------------------------------------------------------
    # TAB 3: Full Strategy & MVP Roadmap
    # -------------------------------------------------------------------------
    with tab3:
        st.markdown("### 🗺️ Full Venture Strategy & 3-Step MVP Launch Plan")
        strat_report = results["venture_strategy"].get("markdown_report", "")
        st.markdown(strat_report)

    # -------------------------------------------------------------------------
    # TAB 4: Live Web Sources
    # -------------------------------------------------------------------------
    with tab4:
        st.markdown("### 🌐 Live Internet Sources Retrieved via DuckDuckGo")
        
        s1 = results["market_research"].get("search_results", [])
        s2 = results["competitor_analysis"].get("search_results", [])
        all_sources = s1 + s2

        if all_sources:
            for idx, src in enumerate(all_sources, start=1):
                st.markdown(f"""
                    <div class="glass-card" style="padding: 1.15rem; margin-bottom: 0.85rem;">
                        <div style="font-weight: 700; color: #2563EB; font-size: 0.95rem;">
                            {idx}. <a href="{src.get('href', '#')}" target="_blank" style="color: #2563EB; text-decoration: none;">{src.get('title', 'Source')}</a>
                        </div>
                        <div style="color: #334155; font-size: 0.88rem; margin-top: 5px; line-height: 1.5;">
                            {src.get('body', '')}
                        </div>
                        <div style="color: #64748B; font-size: 0.75rem; margin-top: 6px; word-break: break-all;">
                            🔗 {src.get('href', '')}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No external links were indexed for this specific query.")
