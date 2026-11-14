"""
VenturePulse AI Configuration Module
Manages environment variables, LLM provider settings, and model catalogs.
"""

import os
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load local environment variables from .env if available
load_dotenv()

APP_NAME = "VenturePulse AI"
APP_SUBTITLE = "Autonomous Startup & Market Validator"
APP_DESCRIPTION = (
    "A multi-agent intelligence suite that autonomously researches market demand, "
    "uncovers real competitors via live internet search, and generates investor-grade venture strategies."
)

# Supported LLM Providers & Models
# Updated to active Gemini 3.8 and Groq GPT-OSS models to eliminate 404 deprecation errors
PROVIDERS = {
    "gemini": {
        "name": "Google Gemini",
        "env_var": "GOOGLE_API_KEY",
        "default_model": os.getenv("DEFAULT_GEMINI_MODEL", "gemini-3.8-flash"),
        "models": [
            "gemini-3.8-flash",
            "gemini-3.8-flash-lite",
        ],
        "key_url": "https://aistudio.google.com/app/apikey"
    },
    "groq": {
        "name": "Groq Cloud",
        "env_var": "GROQ_API_KEY",
        "default_model": os.getenv("DEFAULT_GROQ_MODEL", "openai/gpt-oss-120b"),
        "models": [
            "openai/gpt-oss-120b",
            "openai/gpt-oss-20b",
        ],
        "key_url": "https://console.groq.com/keys"
    }
}

DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "gemini")

def get_api_key(provider: str, user_override_key: Optional[str] = None) -> Optional[str]:
    """
    Retrieve API key with the following precedence:
    1. Direct user input from the Streamlit sidebar
    2. Local environment variable from .env or OS
    """
    if user_override_key and user_override_key.strip():
        return user_override_key.strip()
    
    env_var_name = PROVIDERS.get(provider, {}).get("env_var", "")
    val = os.getenv(env_var_name, "")
    return val.strip() if val else None

# Search Tool Configuration
SEARCH_CONFIG = {
    "max_results_per_query": 5,
    "timeout_seconds": 12,
    "max_retries": 3,
    "backoff_factor": 1.5
}
