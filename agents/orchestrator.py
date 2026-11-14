"""
Multi-Agent Orchestrator for VenturePulse AI.
Executes Market Researcher -> Competitor Intelligence -> Venture Strategist sequentially,
streaming status events and compiling the master executive dossier.
"""

from datetime import datetime
from typing import Dict, Any, Optional, Callable

from agents.market_researcher import MarketResearchAgent
from agents.competitor_analyst import CompetitorAnalystAgent
from agents.venture_strategist import VentureStrategistAgent


class VenturePulseOrchestrator:
    """Manages sequential execution and context passing between the 3 specialized agents."""

    def __init__(
        self,
        provider: str = "gemini",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        simulation_mode: bool = False
    ):
        self.provider = provider
        self.model = model
        self.api_key = api_key
        self.simulation_mode = simulation_mode

        self.agent1 = MarketResearchAgent(provider=provider, model=model, api_key=api_key, simulation_mode=simulation_mode)
        self.agent2 = CompetitorAnalystAgent(provider=provider, model=model, api_key=api_key, simulation_mode=simulation_mode)
        self.agent3 = VentureStrategistAgent(provider=provider, model=model, api_key=api_key, simulation_mode=simulation_mode)

    def execute_pipeline(
        self,
        idea: str,
        location: Optional[str] = None,
        on_step_start: Optional[Callable[[int, str, str], None]] = None,
        on_step_progress: Optional[Callable[[int, str], None]] = None,
        on_step_complete: Optional[Callable[[int, str, Dict[str, Any]], None]] = None
    ) -> Dict[str, Any]:
        """
        Run the 3 agents sequentially, feeding outputs into downstream agents.
        """
        location_str = location if location and location.strip() else "Global"

        # =========================================================================
        # AGENT 1: Market Research Agent
        # =========================================================================
        if on_step_start:
            on_step_start(1, "Market Research Agent", "Gathering live trends, pain points, and demand signals via DuckDuckGo...")

        def agent1_progress(msg: str):
            if on_step_progress:
                on_step_progress(1, msg)

        res1 = self.agent1.run(
            idea=idea,
            location=location_str,
            on_progress=agent1_progress
        )

        if on_step_complete:
            on_step_complete(1, "Market Research Agent", res1)

        # =========================================================================
        # AGENT 2: Competitor Intelligence Agent
        # =========================================================================
        if on_step_start:
            on_step_start(2, "Competitor Intelligence Agent", "Uncovering 3 real competitors, pricing models, and vulnerabilities...")

        def agent2_progress(msg: str):
            if on_step_progress:
                on_step_progress(2, msg)

        res2 = self.agent2.run(
            idea=idea,
            market_research_report=res1["report"],
            location=location_str,
            on_progress=agent2_progress
        )

        if on_step_complete:
            on_step_complete(2, "Competitor Intelligence Agent", res2)

        # =========================================================================
        # AGENT 3: Venture Strategist Agent
        # =========================================================================
        if on_step_start:
            on_step_start(3, "Venture Strategist Agent", "Synthesizing full roadmap, Opportunity Score (1-10), and MVP launch plan...")

        def agent3_progress(msg: str):
            if on_step_progress:
                on_step_progress(3, msg)

        res3 = self.agent3.run(
            idea=idea,
            market_research_report=res1["report"],
            competitor_report=res2["report"],
            location=location_str,
            on_progress=agent3_progress
        )

        if on_step_complete:
            on_step_complete(3, "Venture Strategist Agent", res3)

        # Compile Master Downloadable Markdown Dossier
        master_report = self._build_master_report(
            idea=idea,
            location=location_str,
            res1=res1,
            res2=res2,
            res3=res3
        )

        return {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "idea": idea,
            "location": location_str,
            "provider": self.provider,
            "model": self.model or "default",
            "market_research": res1,
            "competitor_analysis": res2,
            "venture_strategy": res3,
            "metrics": res3.get("metrics", {}),
            "master_markdown": master_report
        }

    def _build_master_report(
        self,
        idea: str,
        location: str,
        res1: Dict[str, Any],
        res2: Dict[str, Any],
        res3: Dict[str, Any]
    ) -> str:
        """Assembles the full multi-agent findings into a downloadable markdown dossier."""
        metrics = res3.get("metrics", {})
        score = metrics.get("market_opportunity_score", "N/A")
        verdict = metrics.get("score_verdict", "N/A")
        now_str = datetime.now().strftime("%B %d, %Y - %H:%M:%S")

        report = f"""# VenturePulse AI — Autonomous Startup & Market Validation Dossier
*Generated on: {now_str}*
*Target Market / Region: {location}*

---

## 🎯 Executive Snapshot
- **Startup Concept**: {idea}
- **Market Opportunity Score**: **{score} / 10** ({verdict})
- **One-Line Value Proposition**: {metrics.get('one_line_value_prop', 'N/A')}
- **Target Audience Profile**: {metrics.get('target_market', 'N/A')}
- **Monetization Model**: {metrics.get('recommended_pricing_model', 'N/A')}
- **Estimated MVP Time-to-Market**: {metrics.get('mvp_time_to_market', '6-8 Weeks')}

---

## 📊 Score Breakdown
| Dimension | Rating (1-10) | Evaluation Focus |
|-----------|---------------|------------------|
| Market Demand & Timing | **{metrics.get('demand_score', 'N/A')}/10** | Macro tailwinds & active buyer urgency |
| Competitive Moat | **{metrics.get('moat_score', 'N/A')}/10** | Defensibility vs existing competitors |
| Monetization & Margins | **{metrics.get('monetization_score', 'N/A')}/10** | Revenue scalability & pricing power |
| Execution Speed | **{metrics.get('execution_speed_score', 'N/A')}/10** | MVP feasibility within 8-12 weeks |

---

# SECTION I: VENTURE STRATEGY & MVP ROADMAP
{res3.get('markdown_report', '')}

---

# SECTION II: COMPETITOR INTELLIGENCE DOSSIER
*(Conducted by Agent 2: Competitor Intelligence Agent)*
{res2.get('report', '')}

---

# SECTION III: LIVE MARKET RESEARCH INTELLIGENCE
*(Conducted by Agent 1: Market Research Agent)*
{res1.get('report', '')}

---
*Report generated autonomously by VenturePulse AI Multi-Agent Engine.*
"""
        return report.strip()
