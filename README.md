# ⚡ VenturePulse AI — Autonomous Startup & Market Validator

> An autonomous multi-agent intelligence web application built with **Streamlit**, **Google Gemini 3.8 Flash**, **Groq Cloud (GPT-OSS)**, and live **DuckDuckGo Internet Search**. Enter any one-line startup idea and watch three specialized AI agents autonomously research market demand, uncover real competitors, and formulate an investor-grade venture strategy.

---

## 🌟 Overview & Key Capabilities

**VenturePulse AI** transforms raw startup concepts into structured, investor-grade validation dossiers in under 60 seconds. Rather than relying on static training data or paid search APIs, it orchestrates a sequential multi-agent workflow that interrogates the live internet in real time.

- 🌐 **Live Web Search (Zero API Cost)**: Uses `ddgs` (DuckDuckGo) to pull current market statistics, active customer complaints, and real competitor pricing.
- 🤖 **Sequential Multi-Agent Architecture**: Findings flow from agent to agent, refining raw web data into executive insights.
- 📊 **Opportunity Score (1–10)**: Rigorous multi-criteria assessment spanning Demand Momentum, Defensibility Moat, Unit Economics, and MVP Speed.
- ⚔️ **Competitor Intelligence Matrix**: Uncovers 3 real existing competitors, mapping their pricing models, strengths, and exploitable vulnerabilities.
- 🚀 **3-Step MVP Launch Plan**: Week-by-week execution roadmap spanning Weeks 1–4 (Build & Smoke Test), Weeks 5–8 (Private Beta), and Weeks 9–12 (Growth & Monetization).
- 🎨 **Modern SaaS Light-Mode UI**: High-contrast, demo-ready light aesthetic inspired by Stripe and Linear with real-time `st.status` progress streaming and 1-click Markdown export.

---

## 🏗️ Multi-Agent Architecture

```mermaid
flowchart TD
    User(["💡 Startup Idea + Target Region"]) --> Orchestrator["⚡ VenturePulse Orchestrator"]
    
    subgraph MultiAgentPipeline["Sequential Agent Pipeline"]
        Orchestrator --> Agent1["🌐 Agent 1: Market Research Agent"]
        Agent1 -- "Live DDGS Search: Trends & Pain Points" --> Web1[("DuckDuckGo Live Search")]
        Web1 --> Agent1
        Agent1 -- "Market Dossier (ICP, Trends, Pain Points)" --> Agent2["🕵️ Agent 2: Competitor Intelligence Agent"]
        
        Agent2 -- "Live DDGS Search: Real Players & Pricing" --> Web2[("DuckDuckGo Live Search")]
        Web2 --> Agent2
        Agent2 -- "Competitor Dossier (3 Players, Pricing, Flaws)" --> Agent3["🏛️ Agent 3: Venture Strategist Agent"]
        
        Agent3 -- "Synthesizes All Findings" --> LLM["Google Gemini 3.8 Flash / Groq"]
        LLM --> Agent3
    end
    
    Agent3 --> UI["📊 Streamlit Interactive Dashboard"]
    UI --> Tab1["Tab 1: Executive Summary & Opportunity Score"]
    UI --> Tab2["Tab 2: Competitor Matrix & Flaws"]
    UI --> Tab3["Tab 3: Full Strategy & 3-Step MVP Roadmap"]
    UI --> Download["📥 Download Dossier (.md)"]
```

### The 3 Specialized Agents

| # | Agent Name | Primary Mission | Search Queries Formulated | Core Deliverables |
|---|------------|-----------------|--------------------------|-------------------|
| **1** | **Market Research Agent** | Discover macro trends, target buyer profile, and unmet customer pain points. | `<idea> market trends growth demand`<br>`<idea> customer pain points problems` | ICP definition, top 3 pain points, market size (TAM/SAM/SOM), and "Why Now" timing catalysts. |
| **2** | **Competitor Intelligence Agent** | Identify 3 real active competitors and dissect their pricing & weaknesses. | `<idea> competitors alternatives software`<br>`<idea> top platforms pricing reviews complaints` | Breakdown of 3 real players, competitor comparison table, and strategic white-space opportunity. |
| **3** | **Venture Strategist Agent** | Synthesize all intelligence into executive strategy and actionable milestones. | Synthesizes Agent 1 + Agent 2 findings | Market Opportunity Score (1–10), Value Proposition hook, Monetization Architecture, and 3-Step MVP Launch Plan. |

---

## 📁 Project Structure

```
venturepulse-ai/
├── app.py                      # Streamlit frontend with status streaming, light SaaS theme & tabs
├── config.py                   # App configuration, provider settings, and key management
├── requirements.txt            # Python dependencies
├── .env.example                # Example environment variable template
├── .env                        # Local environment variables (API keys)
├── README.md                   # Comprehensive project documentation
├── agents/
│   ├── __init__.py
│   ├── base_agent.py           # Unified LLM caller (Gemini 3.8 Flash & Groq) with simulation fallback
│   ├── market_researcher.py    # Agent 1: Market Research & Trends Specialist
│   ├── competitor_analyst.py   # Agent 2: Competitor Intelligence Analyst
│   ├── venture_strategist.py   # Agent 3: Venture Strategist & Startup Studio Partner
│   └── orchestrator.py         # Sequential execution manager & master dossier compiler
├── tools/
│   ├── __init__.py
│   └── search_tool.py          # DuckDuckGo search integration (ddgs) with query cleaning & retries
├── ui/
│   ├── __init__.py
│   ├── styles.py               # Modern SaaS light-mode styling, gradients & badges
│   └── presets.py              # 1-click sample startup presets for fast demos
└── .streamlit/
    └── config.toml             # Custom light theme settings (F8FAFC background, indigo/purple accents)
```

---

## ⚡ Quickstart Guide

### 1. Clone & Enter Project Directory
```bash
cd /home/khushveer/venturepulse-ai
```

### 2. Activate Virtual Environment
A virtual environment has already been created for you:
```bash
source venv/bin/activate
```

*(If setting up on a fresh machine):*
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure API Keys
Copy `.env.example` to `.env` and insert your API key:
```bash
cp .env.example .env
```
Edit `.env`:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
# Or optionally:
GROQ_API_KEY=your_groq_api_key_here
```
> **Note**: If `.env` is omitted, you can paste your API key directly into the Streamlit sidebar input! You can also toggle **"Interactive Demo Mode"** to run the app with live DuckDuckGo web search without needing an API key.

### 4. Run the Application
```bash
streamlit run app.py
```
Open your browser to: **`http://localhost:8501`**

---

## 🖥️ UI & Demo Highlights

1. **Sidebar Controls**:
   - **Engine Switcher**: Select between **Google Gemini (gemini-3.8-flash)** or **Groq Cloud (openai/gpt-oss-120b)**.
   - **Key Status Indicator**: Real-time badge shows whether an API key is active.
   - **One-Click Presets**: Preloaded with 5 diverse startup concepts (Cold Email SaaS, Legacy Code Modernizer, Fresh Dog Food D2C, Construction Estimator, HealthTech Triage).
   - **Fleet Status Widget**: Live badges track each agent through `Idle` ⚪ ➔ `Executing` 🔄 ➔ `Complete` ✅.

2. **Real-Time `st.status` Progress**:
   - Watch the agents formulate search queries, query DuckDuckGo, parse live websites, and synthesize findings step-by-step.

3. **Tabbed Executive Dossier**:
   - **Tab 1: Executive Summary & Score**: Overall Opportunity Score (1–10) with sub-scores, value proposition callout, and target ICP.
   - **Tab 2: Competitor Matrix**: Comprehensive Markdown comparison matrix and competitor flaw teardowns.
   - **Tab 3: Full Strategy & MVP Roadmap**: 3-step MVP launch plan, monetization pricing tiers, and risk mitigation playbook.
   - **Tab 4: Live Web Sources**: Inspect the actual internet URLs and snippets returned by DuckDuckGo.

4. **One-Click Markdown Export**:
   - Download the full multi-agent dossier as a formatted `.md` file for offline presentation or investor pitches.

---

## 🛡️ Error Handling & Resilience
- **Search Resiliency**: The DuckDuckGo search tool incorporates automated query simplification, exponential backoff, and timeouts to ensure zero downtime.
- **Model Fallbacks**: If a specific Gemini model is unavailable, the agent automatically steps down from `gemini-3.8-flash` to `gemini-3.8-flash-lite`. For Groq, it steps down from `openai/gpt-oss-120b` to `openai/gpt-oss-20b` and dynamically queries `client.models.list()` if a 404 is encountered.
- **Demo Mode**: Allows audience demonstrations even in air-gapped or keyless environments.

---

## 📜 License
MIT License. Built with ❤️ for founders, venture studios, and hackathons.
