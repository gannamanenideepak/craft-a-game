"""Configuration, multi-key rotation, and multi-model fallback for PlayForge."""

import os
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini/gemini-3.5-flash-lite")

FALLBACK_MODELS = [
    "gemini/gemini-3.5-flash-lite",
    "gemini/gemini-2.5-flash-lite",
    "gemini/gemini-2.5-flash",
]


def normalize_gemini_model(model: str | None) -> str:
    """Ensure Gemini model names include the 'gemini/' provider prefix."""
    selected = (model or DEFAULT_MODEL).strip()
    if not selected:
        selected = DEFAULT_MODEL
    if "/" not in selected:
        selected = f"gemini/{selected}"
    return selected


def get_server_api_keys() -> list[str]:
    """Return all configured non-placeholder Gemini API keys from env."""
    raw_multi = os.getenv("GEMINI_API_KEYS", "")
    raw_single = os.getenv("GEMINI_API_KEY", "")
    keys: list[str] = []
    for part in f"{raw_multi},{raw_single}".split(","):
        k = part.strip()
        if k and k != "your_gemini_api_key_here" and k not in keys:
            keys.append(k)
    return keys


def has_server_api_key() -> bool:
    """Return True if at least one Gemini API key is configured in env."""
    return len(get_server_api_keys()) > 0


def get_llm_candidates(api_key: str | None = None, model: str | None = None) -> list[tuple[str, str]]:
    """Return ordered (model, api_key) fallback pairs to try."""
    primary_model = normalize_gemini_model(model)
    models = [primary_model] + [m for m in FALLBACK_MODELS if m != primary_model]

    user_key = (api_key or "").strip()
    if user_key and user_key != "your_gemini_api_key_here":
        keys = [user_key]
    else:
        keys = get_server_api_keys()

    if not keys:
        raise ValueError(
            "Missing GEMINI_API_KEY. Set it in your .env file or provide it in Settings."
        )

    candidates: list[tuple[str, str]] = []
    for m in models:
        for k in keys:
            candidates.append((m, k))
    return candidates


def create_llm(api_key: str | None = None, model: str | None = None) -> LLM:
    """Create a CrewAI LLM instance using the primary (model, key) pair."""
    resolved_model, resolved_key = get_llm_candidates(api_key=api_key, model=model)[0]
    return LLM(model=resolved_model, api_key=resolved_key)


def is_fallback_worthy_error(exc: Exception) -> bool:
    """Return True if an error warrants trying the next fallback model or API key."""
    msg = str(exc).lower()
    triggers = (
        "429",
        "resource_exhausted",
        "resource exhausted",
        "quota",
        "rate limit",
        "404",
        "not_found",
        "no longer available",
        "503",
        "unavailable",
        "overloaded",
    )
    return any(t in msg for t in triggers)
