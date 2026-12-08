"""Configuration and LLM factory for Multi-Agent Studio."""

import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini/gemini-3.5-flash-lite")


def normalize_gemini_model(model: str | None) -> str:
    """Ensure Gemini model names include the 'gemini/' provider prefix."""
    selected = (model or DEFAULT_MODEL).strip()
    if not selected:
        selected = DEFAULT_MODEL
    if "/" not in selected:
        selected = f"gemini/{selected}"
    return selected


def create_llm(api_key: str | None = None, model: str | None = None) -> LLM:
    """Create a CrewAI LLM instance configured for Google Gemini."""
    resolved_key = (api_key or os.getenv("GEMINI_API_KEY") or "").strip()
    if not resolved_key or resolved_key == "your_gemini_api_key_here":
        raise ValueError(
            "Missing GEMINI_API_KEY. Set it in your .env file or provide it in the UI."
        )
    resolved_model = normalize_gemini_model(model)
    return LLM(model=resolved_model, api_key=resolved_key)


def has_server_api_key() -> bool:
    """Return True if a non-placeholder GEMINI_API_KEY is configured in env."""
    key = (os.getenv("GEMINI_API_KEY") or "").strip()
    return bool(key and key != "your_gemini_api_key_here")
