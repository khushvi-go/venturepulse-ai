"""
Custom CSS styling and design system for VenturePulse AI.
Bright, engaging, and professional high-contrast Light-Mode UI inspired by Stripe and Linear.
"""

def get_custom_css() -> str:
    """Returns custom CSS for a modern, high-contrast, demo-ready light SaaS aesthetic."""
    return """
    <style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        background-color: #F8FAFC !important;
        color: #0F172A !important;
    }

    code, pre {
        font-family: 'JetBrains Mono', monospace !important;
    }

    /* Fix Streamlit Header & Toolbar Overlap:
       Ensure toolbar/header is transparent so top pills are never cut off or overlapped */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Main Container Padding - Generous Top Padding (3.5rem) to prevent clipped pills */
    .block-container {
        padding-top: 3.5rem !important;
        padding-bottom: 4rem !important;
        max-width: 1200px;
    }

    /* Hero Badge Row - Guaranteed No Clipping with Clean Wrapping & Gap: 10px */
    .badge-row-container {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        align-items: center;
        margin-bottom: 0.85rem;
        margin-top: 0.25rem;
    }

    /* Badge Pills - Semantic Modern SaaS Design */
    .badge-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 13px;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.03em;
        text-transform: uppercase;
        box-shadow: 0 1px 2px 0 rgba(15, 23, 42, 0.04);
        line-height: 1.2;
        white-space: nowrap;
    }

    /* Semantic Status Colors:
       Crisp Emerald Green (#10B981 / #ECFDF5) for active keys, completed agents, high scores */
    .badge-live, .badge-success, .status-active {
        background-color: #ECFDF5 !important;
        color: #10B981 !important;
        border: 1px solid #A7F3D0 !important;
    }

    /* Indigo/Royal Blue for AI Agents and Tech Badges */
    .badge-agent {
        background-color: #EEF2FF !important;
        color: #4F46E5 !important;
        border: 1px solid #C7D2FE !important;
    }

    /* Semantic Status Colors:
       Coral Red (#EF4444 / #FEF2F2) for errors, risk alerts, and competitor weaknesses */
    .badge-error, .badge-risk, .badge-weakness {
        background-color: #FEF2F2 !important;
        color: #EF4444 !important;
        border: 1px solid #FECACA !important;
    }

    /* Risk Alerts & Competitor Weaknesses Cards (Coral Red) */
    .risk-alert-card, .competitor-weakness-card {
        background: #FEF2F2 !important;
        border: 1px solid #FECACA !important;
        border-left: 4px solid #EF4444 !important;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin: 0.75rem 0;
        color: #991B1B !important;
    }

    /* Hero Gradient Title - Royal Blue (#2563EB) to Electric Purple (#7C3AED) */
    .hero-title {
        font-size: 2.85rem;
        font-weight: 800;
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.03em;
        margin-bottom: 0.35rem;
        line-height: 1.15;
    }

    .hero-subtitle {
        font-size: 1.08rem;
        color: #475569 !important;
        font-weight: 400;
        margin-bottom: 1.75rem;
        line-height: 1.6;
    }

    /* Stripe & Linear Inspired Pure White (#FFFFFF) Elevated Cards with Subtle #E2E8F0 Borders */
    .light-card, .glass-card {
        background: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 14px !important;
        padding: 1.5rem;
        box-shadow: 0 1px 3px 0 rgba(15, 23, 42, 0.04), 0 4px 6px -1px rgba(15, 23, 42, 0.03) !important;
        margin-bottom: 1.25rem;
        color: #0F172A !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }

    .light-card:hover, .glass-card:hover {
        border-color: #CBD5E1 !important;
        box-shadow: 0 10px 15px -3px rgba(15, 23, 42, 0.08), 0 4px 6px -2px rgba(15, 23, 42, 0.04) !important;
        transform: translateY(-1px);
    }

    /* Accent Card for Value Proposition - Royal Blue to Electric Purple Accent */
    .light-card-accent, .glass-card-accent {
        background: linear-gradient(145deg, #FFFFFF 0%, #F8FAFC 100%) !important;
        border: 1.5px solid #6366F1 !important;
        border-radius: 14px !important;
        padding: 1.6rem;
        box-shadow: 0 4px 20px -2px rgba(99, 102, 241, 0.12) !important;
        margin-bottom: 1.5rem;
    }

    /* Sidebar Clean SaaS Styling */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E2E8F0 !important;
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem !important;
    }

    /* Agent Status Box in Sidebar */
    .agent-status-box {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 11px 14px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        transition: all 0.15s ease;
    }

    .agent-status-box:hover {
        border-color: #CBD5E1;
    }

    .agent-status-box.agent-done {
        background: #ECFDF5 !important;
        border: 1px solid #A7F3D0 !important;
    }

    .agent-name {
        font-size: 0.87rem;
        font-weight: 700;
        color: #0F172A;
    }

    /* Metric Cards Styling (Elevated White Cards, Crisp Borders & Typography) */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 12px !important;
        padding: 1rem 1.1rem !important;
        box-shadow: 0 1px 3px 0 rgba(15, 23, 42, 0.04) !important;
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.85rem !important;
        font-weight: 800 !important;
        color: #0F172A !important;
        letter-spacing: -0.02em !important;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: #64748B !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Semantic Emerald Green for High Scores & Positive Deltas */
    div[data-testid="stMetricDelta"] {
        color: #10B981 !important;
        font-weight: 700 !important;
    }

    div[data-testid="stMetricDelta"] svg {
        fill: #10B981 !important;
    }

    /* Tabs Styling - Modern SaaS Pill Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #F1F5F9;
        padding: 6px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
    }

    .stTabs [data-baseweb="tab"] {
        height: 42px;
        border-radius: 8px;
        color: #64748B;
        font-weight: 600;
        font-size: 0.92rem;
        padding: 0 18px;
        background-color: transparent;
        border: none;
    }

    .stTabs [data-baseweb="tab"]:hover {
        color: #0F172A;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 6px rgba(37, 99, 235, 0.25) !important;
    }

    /* Generic Buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        letter-spacing: 0.01em;
        border: 1px solid #E2E8F0;
        background: #FFFFFF;
        color: #0F172A;
        transition: all 0.2s ease;
    }

    .stButton > button:hover {
        border-color: #CBD5E1;
        background: #F8FAFC;
        color: #2563EB;
        box-shadow: 0 2px 4px rgba(15, 23, 42, 0.05);
    }

    /* Primary 'Launch AI Agents' Button:
       Vibrant Royal Blue (#2563EB) to Electric Purple (#7C3AED) gradient */
    button[kind="primary"],
    .primary-launch-btn button,
    div[data-testid="stButton"] > button[kind="primary"],
    div.stButton button[kind="primary"] {
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        padding: 0.75rem 2rem !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.35) !important;
        transition: all 0.2s ease !important;
    }

    button[kind="primary"]:hover,
    .primary-launch-btn button:hover,
    div[data-testid="stButton"] > button[kind="primary"]:hover,
    div.stButton button[kind="primary"]:hover {
        background: linear-gradient(135deg, #1D4ED8 0%, #6D28D9 100%) !important;
        transform: translateY(-1px);
        box-shadow: 0 8px 20px 0 rgba(124, 58, 237, 0.45) !important;
        color: #FFFFFF !important;
    }

    /* Download Button */
    div[data-testid="stDownloadButton"] > button {
        background: #FFFFFF !important;
        border: 1.5px solid #2563EB !important;
        color: #2563EB !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
    }

    div[data-testid="stDownloadButton"] > button:hover {
        background: #EFF6FF !important;
        border-color: #1D4ED8 !important;
        color: #1D4ED8 !important;
    }

    /* High-Contrast Tables (Stripe/Linear Clean Style) */
    table {
        width: 100%;
        border-collapse: separate;
        border-spacing: 0;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #E2E8F0;
        margin: 1.25rem 0;
        box-shadow: 0 1px 3px 0 rgba(15, 23, 42, 0.03);
    }

    th {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        font-weight: 700 !important;
        padding: 12px 16px !important;
        text-align: left !important;
        border-bottom: 1px solid #E2E8F0 !important;
        font-size: 0.88rem !important;
    }

    td {
        padding: 12px 16px !important;
        border-bottom: 1px solid #F1F5F9 !important;
        color: #334155 !important;
        background-color: #FFFFFF !important;
        font-size: 0.88rem !important;
        line-height: 1.5 !important;
    }

    tr:last-child td {
        border-bottom: none !important;
    }

    tr:hover td {
        background-color: #F8FAFC !important;
    }

    /* Status containers */
    div[data-testid="stStatusWidget"] {
        border-radius: 12px !important;
        border: 1px solid #E2E8F0 !important;
        background-color: #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04) !important;
        color: #0F172A !important;
    }

    /* Form Inputs */
    div[data-baseweb="textarea"] > div, div[data-baseweb="input"] > div {
        background-color: #FFFFFF !important;
        border-color: #CBD5E1 !important;
        color: #0F172A !important;
        border-radius: 10px !important;
    }

    div[data-baseweb="textarea"] > div:focus-within, div[data-baseweb="input"] > div:focus-within {
        border-color: #4F46E5 !important;
        box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.2) !important;
    }

    /* Alert callouts */
    div[data-testid="stAlert"] {
        border-radius: 10px !important;
        font-weight: 500 !important;
    }

    /* Horizontal 3-Card Agent Pipeline Stepper */
    .agent-stepper {
        display: flex;
        align-items: stretch;
        justify-content: space-between;
        gap: 10px;
        margin: 0.75rem 0 1.25rem 0;
        width: 100%;
    }

    .stepper-card {
        flex: 1 1 0;
        min-width: 0;
        background: #FFFFFF;
        border: 1.5px solid #E2E8F0;
        border-radius: 14px;
        padding: 0.9rem 1.05rem;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        transition: all 0.25s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 6px;
    }

    .stepper-card.is-running {
        background: linear-gradient(135deg, #EFF6FF 0%, #F5F3FF 100%);
        border: 1.5px solid #2563EB;
        animation: stepper-glow 1.6s ease-in-out infinite;
    }

    .stepper-card.is-done {
        background: #ECFDF5;
        border: 1.5px solid #10B981;
        box-shadow: 0 4px 12px -2px rgba(16, 185, 129, 0.18);
    }

    @keyframes stepper-glow {
        0%, 100% {
            border-color: #2563EB;
            box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.18), 0 6px 18px -3px rgba(37, 99, 235, 0.28);
        }
        50% {
            border-color: #7C3AED;
            box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.22), 0 8px 24px -3px rgba(124, 58, 237, 0.36);
        }
    }

    .stepper-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }

    .stepper-title {
        font-size: 0.92rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.01em;
    }

    .stepper-sub {
        font-size: 0.77rem;
        color: #64748B;
        line-height: 1.35;
    }

    .stepper-card.is-running .stepper-sub {
        color: #4338CA;
        font-weight: 500;
    }

    .stepper-card.is-done .stepper-sub {
        color: #047857;
        font-weight: 500;
    }

    .stepper-pill {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        padding: 2px 9px;
        border-radius: 9999px;
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        white-space: nowrap;
    }

    .stepper-pill.idle {
        background: #F1F5F9;
        color: #64748B;
        border: 1px solid #E2E8F0;
    }

    .stepper-pill.running {
        background: linear-gradient(135deg, #2563EB 0%, #7C3AED 100%);
        color: #FFFFFF;
        border: none;
    }

    .stepper-pill.done {
        background: #D1FAE5;
        color: #047857;
        border: 1px solid #6EE7B7;
    }

    .stepper-arrow {
        display: flex;
        align-items: center;
        justify-content: center;
        color: #94A3B8;
        font-size: 1.15rem;
        font-weight: 700;
        user-select: none;
        padding: 0 2px;
    }

    .stepper-arrow.active {
        color: #2563EB;
    }

    .stepper-arrow.done {
        color: #10B981;
    }

    /* Interactive Plotly Chart Wrapper */
    .chart-card-header {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-bottom: none;
        border-radius: 14px 14px 0 0;
        padding: 0.85rem 1.15rem 0.4rem 1.15rem;
    }

    .chart-card-title {
        font-size: 0.95rem;
        font-weight: 800;
        color: #0F172A;
        margin: 0;
    }

    .chart-card-subtitle {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 2px;
    }

    @media (max-width: 768px) {
        .agent-stepper {
            flex-direction: column;
        }
        .stepper-arrow {
            transform: rotate(90deg);
            padding: 2px 0;
        }
    }
    </style>
    """
