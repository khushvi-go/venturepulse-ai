"""
Live Web Search Tool powered by DuckDuckGo (ddgs).
Includes automatic retries, query cleaning, and structured formatting for AI agents.
"""

import time
import re
from typing import List, Dict, Any, Optional, Callable

try:
    from ddgs import DDGS
except ImportError:
    try:
        from duckduckgo_search import DDGS
    except ImportError:
        DDGS = None


def clean_query(query: str) -> str:
    """Clean and simplify a search query for maximum DDG precision."""
    # Strip unnecessary quotes or syntax that can break search
    q = re.sub(r'["\':*?<>|]', ' ', query)
    # Collapse multiple whitespaces
    q = re.sub(r'\s+', ' ', q).strip()
    # Limit query length to reasonable tokens
    words = q.split()
    if len(words) > 12:
        q = " ".join(words[:12])
    return q


def search_web(
    query: str,
    max_results: int = 4,
    on_progress: Optional[Callable[[str], None]] = None
) -> List[Dict[str, str]]:
    """
    Execute a live DuckDuckGo web search with fallback and retry logic.
    Returns a list of dicts: [{'title': str, 'body': str, 'href': str}]
    """
    cleaned = clean_query(query)
    if on_progress:
        on_progress(f"🔍 Searching live web: '{cleaned}'...")

    if DDGS is None:
        if on_progress:
            on_progress("⚠️ Search library not installed. Using simulated search fallback.")
        return []

    results: List[Dict[str, str]] = []
    
    # Try up to 2 attempts (first with full query, then with condensed keywords)
    attempts = [cleaned]
    words = cleaned.split()
    if len(words) > 6:
        # Simplified query fallback
        attempts.append(" ".join(words[:6]))

    for attempt_query in attempts:
        try:
            with DDGS(timeout=10) as ddgs:
                raw_results = list(ddgs.text(attempt_query, max_results=max_results))
                if raw_results:
                    for r in raw_results:
                        title = r.get("title") or "No title"
                        body = r.get("body") or r.get("snippet") or "No description available."
                        href = r.get("href") or r.get("link") or "#"
                        results.append({
                            "title": title.strip(),
                            "body": body.strip(),
                            "href": href.strip()
                        })
                    break
        except Exception as e:
            time.sleep(1.0)
            continue

    if on_progress:
        if results:
            on_progress(f"✅ Found {len(results)} live sources for '{cleaned}'")
        else:
            on_progress(f"ℹ️ No direct matches found for '{cleaned}', using synthesized knowledge.")

    return results


def multi_query_search(
    queries: List[str],
    max_results_per_query: int = 3,
    on_progress: Optional[Callable[[str], None]] = None
) -> List[Dict[str, str]]:
    """
    Run multiple search queries sequentially and merge unique results.
    """
    all_results: List[Dict[str, str]] = []
    seen_urls = set()

    for q in queries:
        res = search_web(q, max_results=max_results_per_query, on_progress=on_progress)
        for item in res:
            url = item.get("href", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_results.append(item)
            elif not url:
                all_results.append(item)
        time.sleep(0.5)  # Friendly politeness delay

    return all_results


def format_search_results_for_llm(results: List[Dict[str, str]]) -> str:
    """Format raw search results into a clean markdown dossier for LLM ingestion."""
    if not results:
        return "No external web search results were retrieved. Proceed with domain analysis."

    lines = ["### Live Web Intelligence Findings:"]
    for i, item in enumerate(results, start=1):
        lines.append(f"{i}. **{item['title']}**")
        lines.append(f"   - Snippet: {item['body']}")
        if item.get('href') and item['href'] != '#':
            lines.append(f"   - Source: {item['href']}")
    return "\n".join(lines)
