"""
Venture Strategist Agent Module.
Synthesizes findings from Market Research and Competitor Intelligence agents into
an investor-ready executive report with metrics, comparison matrix, monetization, and MVP roadmap.
"""

import json
import re
from typing import Optional, Callable, Dict, Any
from agents.base_agent import BaseAgent


VENTURE_STRATEGIST_SYSTEM_PROMPT = """You are the Venture Strategist Agent for VenturePulse AI, acting as a seasoned Principal Venture Capital Partner and Serial Founder.

Your mission is to synthesize all intelligence gathered by the Market Research Agent and the Competitor Intelligence Agent into a decisive, high-caliber Executive Venture Strategy Report.

You MUST provide your response in two parts:
PART 1: A valid JSON block enclosed in ```json and ``` containing the core metrics for rapid dashboard visualization.
PART 2: The full, comprehensive Markdown report.

---
### REQUIRED JSON SCHEMA (Part 1):
```json
{
  "market_opportunity_score": 8.5,
  "score_verdict": "High Potential / Strong Market Pull",
  "demand_score": 9.0,
  "moat_score": 7.5,
  "monetization_score": 8.5,
  "execution_speed_score": 9.0,
  "one_line_value_prop": "A crisp, memorable one-sentence investor-grade value proposition.",
  "target_market": "Primary demographic / firmographic target",
  "recommended_pricing_model": "Usage-Based SaaS / Tiered Subscription / Marketplace Take-Rate",
  "mvp_time_to_market": "6-8 Weeks"
}
```

---
### REQUIRED MARKDOWN STRUCTURE (Part 2):

# VENTURE VALIDATION & STRATEGY DOSSIER

## 1. Executive Value Proposition & Positioning
- **The Core Hook**: [Punchy 2-sentence description]
- **Value Equation**: How it saves time, generates money, or removes critical friction for the user.
- **Unfair Advantage / Moat**: Proprietary data, workflow lock-in, distribution advantage, or network effects.

## 2. Market Opportunity Score (1–10) & Investment Rationale
- **Overall Score**: [e.g. 8.5 / 10]
- **Detailed Rating Rationale**:
  - *Demand Momentum & Market Timing*: [Score/10 & Rationale]
  - *Defensibility & Competitive Moat*: [Score/10 & Rationale]
  - *Monetization & Unit Economics*: [Score/10 & Rationale]
  - *MVP Build Speed & Time-to-Value*: [Score/10 & Rationale]
- **Verdict & Recommendation**: Green light, pivot recommendation, or niche-down focus.

## 3. Comprehensive Competitor Comparison Matrix
Provide an exhaustive Markdown table comparing the Proposed Venture against the 3 Identified Competitors:
| Dimension | Proposed Venture | Competitor 1 | Competitor 2 | Competitor 3 |
|-----------|------------------|--------------|--------------|--------------|
| **Core Focus** | ... | ... | ... | ... |
| **Pricing Model** | ... | ... | ... | ... |
| **Target User** | ... | ... | ... | ... |
| **Primary Moat** | ... | ... | ... | ... |
| **Speed to Value**| ... | ... | ... | ... |
| **Key Vulnerability**| ... | ... | ... | ... |

## 4. Monetization Strategy & Pricing Architecture
- **Primary Revenue Model**: [SaaS / Marketplace / Hybrid]
- **Pricing Tiers**:
  - **Tier 1: Starter / Free Trial**: Price point ($X/mo or free), target user, core feature limitations.
  - **Tier 2: Pro / Growth (Recommended)**: Price point ($Y/mo), target user, key revenue drivers.
  - **Tier 3: Enterprise / Scale**: Price point ($Z/mo or custom), custom SLA, priority features.
- **Unit Economics Outlook**: Estimated CAC payback period, expected LTV:CAC ratio target, gross margin profile.

## 5. 3-Step MVP Launch Plan
A pragmatic, lean, week-by-week roadmap:
- **Phase 1: Build & Validate (Weeks 1–4)**
  - Core MVP feature scope (strict "must-haves", explicit "what NOT to build").
  - Smoke test: Landing page, mock signups, waitlist target (e.g. 250 signups).
  - Validation milestone: 15 customer discovery interviews conducted.
- **Phase 2: Private Beta & Early Traction (Weeks 5–8)**
  - Onboarding 25-50 vetted beta users.
  - Rapid feedback cadence, weekly bug turnaround.
  - Activation metric & NPS threshold before public launch.
- **Phase 3: Public Launch & Growth Loops (Weeks 9–12)**
  - Launch channels (Product Hunt, niche subreddits, founder communities, cold outbound).
  - Referral / viral loops or inbound content engine.
  - Initial revenue milestone (e.g., first 20 paying customers / $2,000 MRR).

## 6. Strategic Risk Matrix & Countermeasures
Identify the top 3 fatal failure modes and precise mitigation tactics:
- **Risk 1 (Distribution/CAC risk)**: [Mitigation]
- **Risk 2 (Feature replication by incumbents)**: [Mitigation]
- **Risk 3 (Retention/Churn risk)**: [Mitigation]

Maintain high strategic rigor, specific metrics, and no boilerplate placeholder text.
"""


class VentureStrategistAgent(BaseAgent):
    """Specialized agent for synthesizing all intelligence into an actionable roadmap and score."""

    def __init__(
        self,
        provider: str = "gemini",
        model: Optional[str] = None,
        api_key: Optional[str] = None,
        simulation_mode: bool = False
    ):
        super().__init__(
            name="Venture Strategist Agent",
            role="Principal Venture Capitalist & Startup Architect",
            system_prompt=VENTURE_STRATEGIST_SYSTEM_PROMPT,
            provider=provider,
            model=model,
            api_key=api_key,
            simulation_mode=simulation_mode
        )

    def run(
        self,
        idea: str,
        market_research_report: str,
        competitor_report: str,
        location: Optional[str] = None,
        on_progress: Optional[Callable[[str], None]] = None
    ) -> Dict[str, Any]:
        """
        Synthesize findings from all agents and produce the final executive report.
        """
        if on_progress:
            on_progress("🏛️ Venture Strategist synthesizing Market & Competitor intelligence...")

        user_prompt = f"""PROPOSED STARTUP VENTURE: {idea}
TARGET MARKET / REGION: {location or 'Global'}

==================================================
AGENT 1: MARKET RESEARCH INTELLIGENCE
==================================================
{market_research_report}

==================================================
AGENT 2: COMPETITOR INTELLIGENCE DOSSIER
==================================================
{competitor_report}

==================================================
INSTRUCTIONS:
Synthesize both dossiers into the required JSON metrics block (Part 1) and the exhaustive Markdown Strategy Dossier (Part 2).
"""
        if on_progress:
            on_progress("📊 Calculating Market Opportunity Score (1-10) and building Competitor Matrix...")

        raw_output = self.generate(user_prompt, temperature=0.5, on_log=on_progress)

        # Parse JSON metrics block from output
        metrics = self._extract_metrics(raw_output)
        markdown_body = self._extract_markdown_body(raw_output)

        return {
            "agent": self.name,
            "idea": idea,
            "metrics": metrics,
            "markdown_report": markdown_body,
            "raw_output": raw_output
        }

    def _coerce_score(self, value: Any, default: float) -> float:
        """Convert a numeric or string score (e.g. '8.5/10') into a clamped float in [0.0, 10.0]."""
        if value is None or isinstance(value, bool):
            return default
        if isinstance(value, (int, float)):
            num = float(value)
        elif isinstance(value, str):
            match = re.search(r'(-?\d+(?:\.\d+)?)', value)
            if not match:
                return default
            num = float(match.group(1))
        else:
            return default

        clamped = max(0.0, min(10.0, num))
        return round(clamped, 1)

    def _extract_markdown_subscores(self, text: str) -> Dict[str, float]:
        """Fallback regex extraction of 0-10 sub-scores from Markdown narrative if JSON is missing."""
        extracted: Dict[str, float] = {}
        patterns = {
            "market_opportunity_score": r'Overall Score[^:\n]*:\s*\*?\*?(\d+(?:\.\d+)?)\s*/\s*10',
            "demand_score": r'Demand Momentum[^:\n]*:\s*\*?\*?(\d+(?:\.\d+)?)\s*/\s*10',
            "moat_score": r'Defensibility[^:\n]*:\s*\*?\*?(\d+(?:\.\d+)?)\s*/\s*10',
            "monetization_score": r'(?:Monetization|Unit Economics)[^:\n]*:\s*\*?\*?(\d+(?:\.\d+)?)\s*/\s*10',
            "execution_speed_score": r'(?:MVP Build Speed|MVP Speed|Execution Speed)[^:\n]*:\s*\*?\*?(\d+(?:\.\d+)?)\s*/\s*10',
        }
        for key, pattern in patterns.items():
            m = re.search(pattern, text, re.IGNORECASE)
            if m:
                extracted[key] = self._coerce_score(m.group(1), 0.0)
        return extracted

    def _extract_metrics(self, text: str) -> Dict[str, Any]:
        """Extract structured JSON metrics from LLM output with numeric validation and safe defaults."""
        default_metrics: Dict[str, Any] = {
            "market_opportunity_score": 8.4,
            "score_verdict": "High Opportunity / Strong Market Demand",
            "demand_score": 8.8,
            "moat_score": 7.6,
            "monetization_score": 8.5,
            "execution_speed_score": 8.9,
            "one_line_value_prop": "A high-velocity solution addressing critical user pain points.",
            "target_market": "High-intent early adopters",
            "recommended_pricing_model": "Tiered SaaS Subscription",
            "mvp_time_to_market": "6-8 Weeks"
        }

        parsed_dict: Optional[Dict[str, Any]] = None

        # Look for ```json ... ``` blocks
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
        if json_match:
            try:
                candidate = json.loads(json_match.group(1))
                if isinstance(candidate, dict):
                    parsed_dict = candidate
            except Exception:
                pass

        # Secondary search for raw json object
        if parsed_dict is None:
            raw_json_match = re.search(r'(\{[\s\S]*?"market_opportunity_score"[\s\S]*?\})', text)
            if raw_json_match:
                try:
                    candidate = json.loads(raw_json_match.group(1))
                    if isinstance(candidate, dict):
                        parsed_dict = candidate
                except Exception:
                    pass

        if parsed_dict:
            alias_map = {
                "demand_momentum_score": "demand_score",
                "defensibility_moat_score": "moat_score",
                "unit_economics_score": "monetization_score",
                "mvp_speed_score": "execution_speed_score",
            }
            for alias_key, canonical_key in alias_map.items():
                if alias_key in parsed_dict and canonical_key not in parsed_dict:
                    parsed_dict[canonical_key] = parsed_dict[alias_key]

            for key, val in parsed_dict.items():
                if val is not None and val != "":
                    default_metrics[key] = val
        else:
            # Fallback to extracting numeric scores directly from Markdown text
            md_scores = self._extract_markdown_subscores(text)
            default_metrics.update(md_scores)

        # Guarantee all 5 scores are clean numeric floats in [0.0, 10.0]
        score_defaults = {
            "market_opportunity_score": 8.4,
            "demand_score": 8.8,
            "moat_score": 7.6,
            "monetization_score": 8.5,
            "execution_speed_score": 8.9,
        }
        for score_key, fallback_val in score_defaults.items():
            default_metrics[score_key] = self._coerce_score(
                default_metrics.get(score_key), fallback_val
            )

        return default_metrics

    def _extract_markdown_body(self, text: str) -> str:
        """Strip the initial JSON code block to provide clean markdown for reading and downloading."""
        # Remove ```json ... ``` code blocks from markdown view
        cleaned = re.sub(r'```json\s*\{.*?\}\s*```', '', text, flags=re.DOTALL).strip()
        # Clean any leading PART 2 tags if present
        cleaned = re.sub(r'^PART 2:?\s*', '', cleaned, flags=re.IGNORECASE).strip()
        return cleaned
