"""
Market Research Agent Module.
Gathers live market trends, audience pain points, and demand signals using DuckDuckGo search.
"""

from typing import Optional, Callable, Dict, Any
from agents.base_agent import BaseAgent
from tools.search_tool import search_web, format_search_results_for_llm


MARKET_RESEARCH_SYSTEM_PROMPT = """You are the Market Research Agent for VenturePulse AI.
Your mission is to perform deep, objective, data-backed market analysis on early-stage business concepts.
You are given a startup idea, an optional target location/market, and live search results from DuckDuckGo.

Analyze the live web search findings and your deep knowledge to produce an exhaustive Market Research Dossier.
Format your output in clean, compelling Markdown using the following strict structure:

### 1. Market Opportunity Overview & Macro Trends
- Sector categorization and current market dynamics.
- Top 3 macro tailwinds driving growth in 2025-2026.

### 2. Ideal Customer Profile (ICP) & Target Audience
- Primary buyer persona vs end-user persona.
- Demographic, psychographic, or B2B firmographic profile.
- Typical workflow and where current friction exists.

### 3. Critical Unmet Customer Pain Points
- **Pain Point #1**: [Name & Description with real-world impact]
- **Pain Point #2**: [Name & Description with real-world impact]
- **Pain Point #3**: [Name & Description with real-world impact]

### 4. Demand Signals & Market Validation
- Live evidence of customer interest, search queries, community discussions (Reddit/X/Forums), or industry reports.
- Consumer/B2B willingness to pay for a better alternative.

### 5. Market Sizing & Growth Projections
- Total Addressable Market (TAM) / Serviceable Available Market (SAM) / Serviceable Obtainable Market (SOM) estimation.
- Projected CAGR and growth rate indicators.

### 6. "Why Now?" Strategic Timing Factor
- Technological, regulatory, economic, or behavioral catalysts making this idea timely right now.

Ensure your tone is analytical, realistic, and free of vague fluff. Incorporate specific findings from the provided web search.
"""


class MarketResearchAgent(BaseAgent):
    """Specialized agent for researching market trends and customer demand."""

    def __init__(
        self,
        provider: str = "gemini",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        simulation_mode: bool = False
    ):
        super().__init__(
            name="Market Research Agent",
            role="Market Research & Consumer Insights Specialist",
            system_prompt=MARKET_RESEARCH_SYSTEM_PROMPT,
            provider=provider,
            model=model,
            api_key=api_key,
            simulation_mode=simulation_mode
        )

    def run(
        self,
        idea: str,
        location: Optional[str] = None,
        on_progress: Optional[Callable[[str], None]] = None
    ) -> Dict[str, Any]:
        """
        Execute market research: search the web, analyze data, and return dossier.
        """
        loc_str = f" in {location}" if location and location.strip() else ""
        if on_progress:
            on_progress(f"🔎 Formulating market trend queries for: '{idea}'{loc_str}")

        # Run targeted live searches
        query1 = f"{idea} market trends growth demand 2025 2026"
        query2 = f"{idea} target audience customer pain points problems"
        
        results1 = search_web(query1, max_results=3, on_progress=on_progress)
        results2 = search_web(query2, max_results=3, on_progress=on_progress)

        combined_results = results1 + [r for r in results2 if r.get("href") not in {x.get("href") for x in results1}]
        formatted_sources = format_search_results_for_llm(combined_results)

        user_prompt = f"""STARTUP IDEA: {idea}
TARGET MARKET / REGION: {location or 'Global'}

LIVE WEB RESEARCH SOURCES:
{formatted_sources}

Please synthesize these live web findings into the structured Market Research Dossier defined in your instructions.
"""
        if on_progress:
            on_progress("🧠 Synthesizing live web intelligence and market demand signals...")

        report = self.generate(user_prompt, temperature=0.6, on_log=on_progress)

        return {
            "agent": self.name,
            "idea": idea,
            "location": location or "Global",
            "search_results": combined_results,
            "report": report
        }
