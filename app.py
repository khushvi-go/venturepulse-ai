"""
VenturePulse AI — Autonomous Startup & Market Validator
Main Streamlit Application.
Bright, engaging & professional Light-Mode UI inspired by Stripe and Linear.
"""

import sys
import os
import re
import time
import unicodedata
from datetime import datetime

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import streamlit as st

try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    go = None
    PLOTLY_AVAILABLE = False

try:
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos
    FPDF_AVAILABLE = True
except ImportError:
    FPDF = None
    XPos = None
    YPos = None
    FPDF_AVAILABLE = False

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
from ui.three_hero import render_threejs_hero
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


def _safe_score(value, default: float = 8.0) -> float:
    """Safely convert a sub-score to a float clamped in [0.0, 10.0]."""
    if value is None or isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return round(max(0.0, min(10.0, float(value))), 1)
    if isinstance(value, str):
        m = re.search(r'(-?\d+(?:\.\d+)?)', value)
        if m:
            return round(max(0.0, min(10.0, float(m.group(1)))), 1)
    return default


def render_agent_stepper(agent_status: dict) -> str:
    """Return HTML for the horizontal 3-Card Agent Pipeline Stepper."""
    steps = [
        (1, "1. Market Researcher", "Live trends, demand signals & ICP"),
        (2, "2. Competitor Analyst", "3 real players, pricing & flaws"),
        (3, "3. Venture Strategist", "Score (0-10), 3D landscape & MVP"),
    ]
    badge_meta = {
        "idle": ("Standby", "idle"),
        "running": ("Running...", "running"),
        "done": ("Completed", "done"),
    }

    parts = ['<div class="agent-stepper">']
    for idx, (aid, title, subtitle) in enumerate(steps):
        state = agent_status.get(aid, "idle")
        card_cls = "stepper-card"
        if state == "running":
            card_cls += " is-running"
        elif state == "done":
            card_cls += " is-done"

        pill_label, pill_cls = badge_meta.get(state, badge_meta["idle"])
        parts.append(
            f'<div class="{card_cls}">'
            f'<div class="stepper-header">'
            f'<span class="stepper-title">{title}</span>'
            f'<span class="stepper-pill {pill_cls}">{pill_label}</span>'
            f'</div>'
            f'<div class="stepper-sub">{subtitle}</div>'
            f'</div>'
        )
        if idx < len(steps) - 1:
            arrow_cls = "stepper-arrow"
            if state == "done":
                arrow_cls += " done"
            elif state == "running":
                arrow_cls += " active"
            parts.append(f'<div class="{arrow_cls}">&#10132;</div>')

    parts.append("</div>")
    return "".join(parts)


def build_3d_opportunity_terrain(
    demand_score: float,
    speed_score: float,
    opp_score: float,
    moat_score: float,
    econ_score: float,
):
    """Build an interactive 3D WebGL Venture Opportunity Terrain (Surface + Scatter3d pin)."""
    grid_vals = np.linspace(0.0, 10.0, 32)
    X, Y = np.meshgrid(grid_vals, grid_vals)
    base_factor = (moat_score + econ_score) / 2.0

    # Smooth strategic opportunity surface modulated by demand & execution speed
    Z = (
        0.44 * X
        + 0.36 * Y
        + 0.20 * base_factor
        + 0.45 * np.sin(X * 0.65) * np.cos(Y * 0.65)
    )
    # Blend smoothly toward the venture's actual opportunity score near its coordinates
    dist_sq = (X - demand_score) ** 2 + (Y - speed_score) ** 2
    influence = np.exp(-dist_sq / 4.5)
    Z = np.clip((1.0 - 0.65 * influence) * Z + (0.65 * influence) * opp_score, 0.0, 10.0)

    colorscale = [
        [0.0, "#E2E8F0"],
        [0.35, "#93C5FD"],
        [0.65, "#2563EB"],
        [0.85, "#7C3AED"],
        [1.0, "#10B981"],
    ]

    fig = go.Figure()

    fig.add_trace(
        go.Surface(
            x=X,
            y=Y,
            z=Z,
            colorscale=colorscale,
            cmin=0,
            cmax=10,
            opacity=0.86,
            showscale=True,
            colorbar=dict(
                title=dict(text="Score", font=dict(color="#0F172A", size=11)),
                tickfont=dict(color="#475569", size=10),
                thickness=12,
                len=0.72,
            ),
            contours=dict(
                z=dict(
                    show=True,
                    usecolormap=True,
                    highlightcolor="#0F172A",
                    project=dict(z=True),
                )
            ),
            hovertemplate=(
                "Market Demand: %{x:.1f}<br>"
                "Execution Speed: %{y:.1f}<br>"
                "Terrain Score: %{z:.1f}/10<extra></extra>"
            ),
            name="Opportunity Terrain",
        )
    )

    # Vertical stem from floor to venture pin
    fig.add_trace(
        go.Scatter3d(
            x=[demand_score, demand_score],
            y=[speed_score, speed_score],
            z=[0.0, opp_score],
            mode="lines",
            line=dict(color="#10B981", width=5),
            showlegend=False,
            hoverinfo="skip",
        )
    )

    # Outer glowing Emerald halo
    fig.add_trace(
        go.Scatter3d(
            x=[demand_score],
            y=[speed_score],
            z=[opp_score],
            mode="markers",
            marker=dict(size=18, color="#10B981", opacity=0.32),
            showlegend=False,
            hoverinfo="skip",
        )
    )

    # Core Emerald 3D Pin
    fig.add_trace(
        go.Scatter3d(
            x=[demand_score],
            y=[speed_score],
            z=[opp_score],
            mode="markers+text",
            marker=dict(
                size=9,
                color="#10B981",
                line=dict(color="#FFFFFF", width=2),
            ),
            text=[f"Your Venture ({opp_score:.1f}/10)"],
            textposition="top center",
            textfont=dict(color="#0F172A", size=12, family="Plus Jakarta Sans"),
            hovertemplate=(
                "<b>Your Venture</b><br>"
                f"Market Demand: {demand_score:.1f}/10<br>"
                f"Execution Speed: {speed_score:.1f}/10<br>"
                f"Opportunity Score: {opp_score:.1f}/10<extra></extra>"
            ),
            name="Your Venture",
        )
    )

    fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        height=410,
        paper_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#0F172A"),
        scene=dict(
            bgcolor="#F8FAFC",
            dragmode="turntable",
            xaxis=dict(
                title="Market Demand",
                range=[0, 10],
                backgroundcolor="#F8FAFC",
                gridcolor="#CBD5E1",
                zerolinecolor="#94A3B8",
                tickfont=dict(color="#475569", size=10),
            ),
            yaxis=dict(
                title="Execution Speed",
                range=[0, 10],
                backgroundcolor="#F8FAFC",
                gridcolor="#CBD5E1",
                zerolinecolor="#94A3B8",
                tickfont=dict(color="#475569", size=10),
            ),
            zaxis=dict(
                title="Opportunity Score",
                range=[0, 10.5],
                backgroundcolor="#F8FAFC",
                gridcolor="#CBD5E1",
                zerolinecolor="#94A3B8",
                tickfont=dict(color="#475569", size=10),
            ),
            camera=dict(eye=dict(x=1.55, y=-1.55, z=1.15)),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=0.98,
            xanchor="left",
            x=0.02,
            bgcolor="rgba(255,255,255,0.8)",
        ),
    )
    return fig


def build_4axis_radar(
    demand_score: float,
    moat_score: float,
    econ_score: float,
    speed_score: float,
):
    """Build a 4-Axis Radar Chart shaded in semi-transparent Electric Purple / Royal Blue."""
    categories = [
        "Demand Momentum",
        "Defensibility Moat",
        "Unit Economics",
        "MVP Speed",
        "Demand Momentum",
    ]
    values = [demand_score, moat_score, econ_score, speed_score, demand_score]
    benchmark = [7.0, 7.0, 7.0, 7.0, 7.0]

    fig = go.Figure()

    fig.add_trace(
        go.Scatterpolar(
            r=benchmark,
            theta=categories,
            mode="lines",
            line=dict(color="#94A3B8", width=1.5, dash="dash"),
            name="VC Benchmark (7.0)",
            hovertemplate="%{theta}: %{r:.1f}/10<extra>VC Benchmark</extra>",
        )
    )

    fig.add_trace(
        go.Scatterpolar(
            r=values,
            theta=categories,
            fill="toself",
            fillcolor="rgba(124, 58, 237, 0.22)",
            line=dict(color="#2563EB", width=3),
            marker=dict(size=8, color="#7C3AED", line=dict(color="#FFFFFF", width=1.5)),
            name="Your Venture",
            hovertemplate="<b>%{theta}</b>: %{r:.1f}/10<extra></extra>",
        )
    )

    fig.update_layout(
        margin=dict(l=45, r=45, t=28, b=32),
        height=410,
        paper_bgcolor="#FFFFFF",
        font=dict(family="Plus Jakarta Sans, sans-serif", color="#0F172A"),
        polar=dict(
            bgcolor="#F8FAFC",
            radialaxis=dict(
                visible=True,
                range=[0, 10],
                tickvals=[2, 4, 6, 8, 10],
                gridcolor="#E2E8F0",
                linecolor="#CBD5E1",
                tickfont=dict(color="#64748B", size=10),
            ),
            angularaxis=dict(
                gridcolor="#E2E8F0",
                linecolor="#CBD5E1",
                tickfont=dict(color="#0F172A", size=11),
            ),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.12,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color="#334155"),
        ),
        showlegend=True,
    )
    return fig


def sanitize_pdf_text(text: str) -> str:
    """
    Sanitize Unicode, emojis, and typographic punctuation so FPDF core fonts
    never raise encoding exceptions during PDF export.
    """
    if not text:
        return ""
    replacements = {
        "\u2014": "-",   # em-dash
        "\u2013": "-",   # en-dash
        "\u2018": "'",   # left single quote
        "\u2019": "'",   # right single quote
        "\u201c": '"',   # left double quote
        "\u201d": '"',   # right double quote
        "\u2022": "-",   # bullet
        "\u25cf": "-",   # black circle
        "\u25aa": "-",   # small square
        "\u2794": "->",  # heavy arrow
        "\u2192": "->",  # right arrow
        "\u279c": "->",  # round-tipped arrow
        "\u2026": "...", # ellipsis
        "\u00d7": "x",   # multiplication sign
        "\u2265": ">=",  # >=
        "\u2264": "<=",  # <=
        "\u00a0": " ",   # non-breaking space
        "\u200b": "",    # zero-width space
        "\ufe0f": "",    # variation selector
    }
    cleaned = str(text)
    for src, dst in replacements.items():
        cleaned = cleaned.replace(src, dst)

    cleaned = unicodedata.normalize("NFKD", cleaned)
    cleaned = cleaned.encode("latin-1", errors="ignore").decode("latin-1")
    cleaned = re.sub(r'[ \t]{2,}', ' ', cleaned)
    return cleaned.strip()


def _strip_md_inline(text: str) -> str:
    """Remove inline Markdown emphasis/backticks while keeping clean readable text."""
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    text = re.sub(r'__(.*?)__', r'\1', text)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    text = re.sub(r'`([^`]*)`', r'\1', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'\1 (\2)', text)
    return sanitize_pdf_text(text)


def generate_executive_pdf(results: dict) -> bytes:
    """Generate a clean, Unicode-safe Executive Validation PDF dossier using fpdf2."""
    if not FPDF_AVAILABLE:
        raise RuntimeError("fpdf2 is not installed. Run: pip install fpdf2")

    class VenturePDF(FPDF):
        def header(self):
            if self.page_no() > 1:
                self.set_font("Helvetica", "B", 8)
                self.set_text_color(100, 116, 139)
                self.cell(0, 6, "VenturePulse AI - Executive Validation Dossier", align="L")
                self.ln(8)

        def footer(self):
            self.set_y(-13)
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(100, 116, 139)
            self.cell(0, 8, f"VenturePulse AI  |  Page {self.page_no()}/{{nb}}", align="C")

    pdf = VenturePDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(15, 15, 15)
    pdf.add_page()

    # Executive Title Banner
    pdf.set_fill_color(37, 99, 235)  # Royal Blue #2563EB
    pdf.rect(15, 14, 180, 22, style="F")
    pdf.set_xy(20, 17)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "VenturePulse AI - Executive Validation Dossier", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_x(20)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(224, 231, 255)
    ts_str = sanitize_pdf_text(results.get("timestamp", ""))
    loc_str = sanitize_pdf_text(results.get("location", "Global"))
    pdf.cell(0, 6, f"Generated: {ts_str}   |   Target Market: {loc_str}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_y(41)

    # Startup Concept Box
    idea_text = sanitize_pdf_text(results.get("idea", "Startup Concept"))
    pdf.set_fill_color(248, 250, 252)
    pdf.set_draw_color(203, 213, 225)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(180, 6, f"Startup Concept: {idea_text}", border=1, fill=True)
    pdf.ln(3)

    # Metrics Snapshot Table
    metrics = results.get("metrics", {})
    opp = _safe_score(metrics.get("market_opportunity_score"), 8.4)
    dem = _safe_score(metrics.get("demand_score"), 8.8)
    moat = _safe_score(metrics.get("moat_score"), 7.6)
    econ = _safe_score(metrics.get("monetization_score"), 8.5)
    spd = _safe_score(metrics.get("execution_speed_score"), 8.9)
    verdict = sanitize_pdf_text(str(metrics.get("score_verdict", "Strong Market Opportunity")))
    value_prop = sanitize_pdf_text(str(metrics.get("one_line_value_prop", "")))

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(37, 99, 235)
    pdf.cell(0, 7, "Executive Score Snapshot", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(15, 23, 42)
    score_line = (
        f"Opportunity: {opp}/10   |   Demand: {dem}/10   |   "
        f"Moat: {moat}/10   |   Unit Econ: {econ}/10   |   MVP Speed: {spd}/10"
    )
    pdf.set_fill_color(239, 246, 255)
    pdf.multi_cell(180, 6.5, score_line, border=1, fill=True)
    pdf.set_font("Helvetica", "", 9.5)
    if verdict:
        pdf.multi_cell(180, 5.5, f"Verdict: {verdict}")
    if value_prop:
        pdf.multi_cell(180, 5.5, f"Value Proposition: {value_prop}")
    pdf.ln(4)

    # Render Master Markdown Body Safely
    master_md = results.get("master_markdown", "")
    for raw_line in master_md.splitlines():
        line = raw_line.strip()
        if not line:
            pdf.ln(2)
            continue

        # Horizontal rule
        if re.match(r'^-{3,}$', line):
            y_pos = pdf.get_y() + 1
            pdf.set_draw_color(203, 213, 225)
            pdf.line(15, y_pos, 195, y_pos)
            pdf.ln(4)
            continue

        # Markdown Headings
        if line.startswith("# "):
            heading = _strip_md_inline(line[2:])
            if heading:
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 13)
                pdf.set_text_color(37, 99, 235)
                pdf.multi_cell(180, 7, heading)
                pdf.ln(1)
            continue
        if line.startswith("## "):
            heading = _strip_md_inline(line[3:])
            if heading:
                pdf.ln(1.5)
                pdf.set_font("Helvetica", "B", 11)
                pdf.set_text_color(15, 23, 42)
                pdf.multi_cell(180, 6.5, heading)
            continue
        if line.startswith("### ") or line.startswith("#### "):
            heading = _strip_md_inline(re.sub(r'^#{3,4}\s*', '', line))
            if heading:
                pdf.set_font("Helvetica", "B", 10)
                pdf.set_text_color(124, 58, 237)
                pdf.multi_cell(180, 6, heading)
            continue

        # Skip markdown table separator lines |---|---|
        if line.startswith("|") and re.match(r'^[\|\s:\-]+$', line):
            continue

        # Format markdown table rows cleanly
        if line.startswith("|") and line.endswith("|"):
            cells = [_strip_md_inline(c) for c in line.strip("|").split("|")]
            row_text = " | ".join(c for c in cells if c)
            if row_text:
                pdf.set_font("Helvetica", "", 8.5)
                pdf.set_text_color(51, 65, 85)
                pdf.multi_cell(180, 5, row_text)
            continue

        # Bullet points
        if re.match(r'^[-*]\s+', line):
            bullet_text = _strip_md_inline(re.sub(r'^[-*]\s+', '', line))
            if bullet_text:
                pdf.set_font("Helvetica", "", 9.5)
                pdf.set_text_color(30, 41, 59)
                pdf.set_x(18)
                pdf.multi_cell(177, 5.2, f"- {bullet_text}")
            continue

        # Standard paragraph
        para_text = _strip_md_inline(line)
        if para_text:
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(180, 5.2, para_text)

    return bytes(pdf.output())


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
# Main Hero Header (Interactive Three.js 3D AI Neural Network Banner)
# -----------------------------------------------------------------------------
st.markdown("""
    <div class="badge-row-container">
        <span class="badge-pill badge-live">● Live Web Search (DDGS)</span>
        <span class="badge-pill badge-agent">3 Specialized Agents</span>
        <span class="badge-pill badge-agent">Gemini 3.8 Flash / Groq</span>
    </div>
""", unsafe_allow_html=True)

render_threejs_hero()
st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)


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
# Horizontal 3-Card Agent Pipeline Stepper (Live Animated Status)
# -----------------------------------------------------------------------------
stepper_placeholder = st.empty()
stepper_placeholder.markdown(
    render_agent_stepper(st.session_state["agent_status"]),
    unsafe_allow_html=True,
)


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

    # Reset agent statuses and update live stepper
    st.session_state["agent_status"] = {1: "running", 2: "idle", 3: "idle"}
    st.session_state["results"] = None
    stepper_placeholder.markdown(
        render_agent_stepper(st.session_state["agent_status"]),
        unsafe_allow_html=True,
    )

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
            stepper_placeholder.markdown(
                render_agent_stepper(st.session_state["agent_status"]),
                unsafe_allow_html=True,
            )
            status_box.update(label=f"🤖 Agent {agent_idx}/3 [{agent_name}] running: {desc}", state="running")
            append_log(agent_idx, f"**Started Agent {agent_idx} ({agent_name})**: {desc}")

        def on_step_progress(agent_idx: int, msg: str):
            append_log(agent_idx, msg)

        def on_step_complete(agent_idx: int, agent_name: str, result: dict):
            st.session_state["agent_status"][agent_idx] = "done"
            stepper_placeholder.markdown(
                render_agent_stepper(st.session_state["agent_status"]),
                unsafe_allow_html=True,
            )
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
    
    # Top Action Bar with Markdown & Executive PDF Download Buttons
    top_col1, top_col2, top_col3 = st.columns([2.4, 1.1, 1.15])
    with top_col1:
        st.markdown(f"""
            <div style="display: flex; align-items: baseline; gap: 12px; flex-wrap: wrap;">
                <h3 style="margin: 0; color: #0F172A; font-weight: 800;">📈 Validation Intelligence Dossier</h3>
                <span style="color: #64748B; font-size: 0.82rem;">Generated: {results['timestamp']}</span>
            </div>
        """, unsafe_allow_html=True)
    report_ts = int(time.time())
    with top_col2:
        clean_filename = f"venturepulse_report_{report_ts}.md"
        st.download_button(
            label="📥 Download Report (.md)",
            data=results["master_markdown"],
            file_name=clean_filename,
            mime="text/markdown",
            use_container_width=True
        )
    with top_col3:
        if FPDF_AVAILABLE:
            try:
                pdf_bytes = generate_executive_pdf(results)
                st.download_button(
                    label="📄 Download Executive PDF",
                    data=pdf_bytes,
                    file_name=f"venturepulse_executive_{report_ts}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            except Exception as pdf_err:
                st.warning(f"PDF export unavailable: {pdf_err}")
        else:
            st.button(
                "📄 Download Executive PDF",
                disabled=True,
                help="Install fpdf2 to enable 1-click Executive PDF export.",
                use_container_width=True
            )

    metrics = results.get("metrics", {})
    score = _safe_score(metrics.get("market_opportunity_score"), 8.4)
    demand_val = _safe_score(metrics.get("demand_score"), 8.8)
    moat_val = _safe_score(metrics.get("moat_score"), 7.6)
    econ_val = _safe_score(metrics.get("monetization_score"), 8.5)
    speed_val = _safe_score(metrics.get("execution_speed_score"), 8.9)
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
            label="Demand Momentum",
            value=f"{demand_val} / 10",
            delta="Accelerating"
        )
    with m_col3:
        st.metric(
            label="Defensibility Moat",
            value=f"{moat_val} / 10",
            delta="Viable Wedge"
        )
    with m_col4:
        st.metric(
            label="Unit Economics",
            value=f"{econ_val} / 10",
            delta="High LTV"
        )
    with m_col5:
        st.metric(
            label="MVP Time-to-Market",
            value=metrics.get("mvp_time_to_market", "6-8 Weeks"),
            delta=f"Speed {speed_val}/10"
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
    # TAB 1: Executive Summary & Score (with Interactive 3D WebGL Venture Landscape)
    # -------------------------------------------------------------------------
    with tab1:
        st.markdown("### 🏔️ Interactive 3D WebGL Venture Landscape")
        if PLOTLY_AVAILABLE:
            chart_col1, chart_col2 = st.columns([1.15, 1])
            with chart_col1:
                st.markdown("""
                    <div class="chart-card-header">
                        <div class="chart-card-title">3D Venture Opportunity Terrain</div>
                        <div class="chart-card-subtitle">Drag to rotate, scroll to zoom — Emerald pin marks your startup landing zone</div>
                    </div>
                """, unsafe_allow_html=True)
                terrain_fig = build_3d_opportunity_terrain(
                    demand_score=demand_val,
                    speed_score=speed_val,
                    opp_score=score,
                    moat_score=moat_val,
                    econ_score=econ_val,
                )
                st.plotly_chart(
                    terrain_fig,
                    use_container_width=True,
                    config={"displayModeBar": True, "displaylogo": False},
                )
            with chart_col2:
                st.markdown("""
                    <div class="chart-card-header">
                        <div class="chart-card-title">4-Axis Venture Scorecard Radar</div>
                        <div class="chart-card-subtitle">Demand Momentum, Defensibility Moat, Unit Economics & MVP Speed</div>
                    </div>
                """, unsafe_allow_html=True)
                radar_fig = build_4axis_radar(
                    demand_score=demand_val,
                    moat_score=moat_val,
                    econ_score=econ_val,
                    speed_score=speed_val,
                )
                st.plotly_chart(
                    radar_fig,
                    use_container_width=True,
                    config={"displayModeBar": False, "displaylogo": False},
                )
        else:
            st.info("Install `plotly` (`pip install plotly`) to view interactive 3D Venture Landscape visualizations.")

        st.markdown("---")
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
