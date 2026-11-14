"""
Competitor Intelligence Agent Module.
Discovers 3 real existing competitors via live DuckDuckGo web search,
analyzing their pricing models, core strengths, and critical weaknesses.
"""

from typing import Optional, Callable, Dict, Any
from agents.base_agent import BaseAgent
from tools.search_tool import search_web, format_search_results_for_llm


COMPETITOR_SYSTEM_PROMPT = """You are the Competitor Intelligence Agent for VenturePulse AI.
Your task is to uncover REAL, active market competitors, dissect their business models, and identify their strategic vulnerabilities.

You receive:
1. Startup Idea
2. Target Market / Location
3. Market Research Dossier from Agent 1
4. Live Web Search Results targeting competitors and alternative software/services

Synthesize this data to produce an exhaustive Competitor Intelligence Report in clean Markdown:

### 1. Competitive Landscape Overview
- Market structure (Fragmented, Oligopoly, Red Ocean vs Blue Ocean).
- Incumbents vs emerging AI/modern startups in this space.

### 2. Deep Dive on 3 Real Competitors
Identify exactly 3 real, active companies/products. For EACH:
- **Competitor Name**: [Company/Product Name]
- **Estimated Pricing & Business Model**: [e.g. Freemium with $29/mo Pro tier, enterprise quote-based, transaction fee, etc.]
- **Core Value Proposition**: [What they sell to customers]
- **Key Weaknesses & Customer Grievances**: [What real users complain about, high churn reasons, missing features, poor UX, or slow support]

### 3. Competitor Intelligence Matrix
Provide a formatted Markdown table comparing all 3 competitors:
| Competitor | Target Customer | Pricing & Business Model | Core Strength | Critical Weakness / Gap |
|------------|-----------------|--------------------------|---------------|--------------------------|

### 4. Strategic White Space & Wedge Opportunity
- The specific underserved niche or angle that incumbent competitors are ignoring.
- How the user's startup can position itself as an irresistible alternative.

Do not fabricate companies. Use the real companies discovered in the live web search or industry knowledge.
"""


class CompetitorAnalystAgent(BaseAgent):
    """Specialized agent for discovering competitors, pricing models, and vulnerabilities."""

    def __init__(
        self,
        provider: str = "gemini",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        simulation_mode: bool = False
    ):
        super().__init__(
            name="Competitor Intelligence Agent",
            role="Competitive Intelligence & Market Positioning Analyst",
            system_prompt=COMPETITOR_SYSTEM_PROMPT,
            provider=provider,
            model=model,
            api_key=api_key,
            simulation_mode=simulation_mode
        )

    def run(
        self,
        idea: str,
        market_research_report: str,
        location: Optional[str] = None,
        on_progress: Optional[Callable[[str], None]] = None
    ) -> Dict[str, Any]:
        """
        Execute competitor research: search the web for existing players and weaknesses.
        """
        if on_progress:
            on_progress(f"🕵️ Searching web for real competitors and alternatives to: '{idea}'")

        # Query formulations targeting competitors and pricing
        q1 = f"{idea} competitors alternatives software companies"
        q2 = f"{idea} top platforms pricing reviews complaints"

        results1 = search_web(q1, max_results=3, on_progress=on_progress)
        results2 = search_web(q2, max_results=3, on_progress=on_progress)

        combined_results = results1 + [r for r in results2 if r.get("href") not in {x.get("href") for x in results1}]
        formatted_sources = format_search_results_for_llm(combined_results)

        user_prompt = f"""STARTUP IDEA: {idea}
TARGET REGION: {location or 'Global'}

FINDINGS FROM AGENT 1 (MARKET RESEARCH):
{market_research_report[:2000]}

LIVE WEB COMPETITOR SEARCH RESULTS:
{formatted_sources}

Please synthesize these findings and generate the complete Competitor Intelligence Report following your structured instructions.
"""
        if on_progress:
            on_progress("⚖️ Dissecting competitor pricing tiers, strengths, and exploitable weaknesses...")

        report = self.generate(user_prompt, temperature=0.6, on_log=on_progress)

        return {
            "agent": self.name,
            "idea": idea,
            "search_results": combined_results,
            "report": report
        }
