import os
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

PROVIDER_ORDER = ["groq", "openrouter", "gemini", "openai"]


def call_llm(system_prompt: str, user_content: str, preferred_provider: str = None) -> dict:
    """Unified LLM call with automatic fallback chain."""
    providers = list(PROVIDER_ORDER)
    if preferred_provider and preferred_provider in providers:
        providers.remove(preferred_provider)
        providers.insert(0, preferred_provider)

    last_error = None
    for provider in providers:
        try:
            if provider == "groq":
                from services.groq_provider import call_groq
                if not os.getenv("GROQ_API_KEY"):
                    continue
                return call_groq(system_prompt, user_content)
            elif provider == "openrouter":
                from services.openrouter_provider import call_openrouter
                if not os.getenv("OPENROUTER_API_KEY"):
                    continue
                return call_openrouter(system_prompt, user_content)
            elif provider == "gemini":
                from services.gemini_provider import call_gemini
                if not os.getenv("GEMINI_API_KEY"):
                    continue
                return call_gemini(system_prompt, user_content)
            elif provider == "openai":
                from services.openai_provider import call_openai
                if not os.getenv("OPENAI_API_KEY"):
                    continue
                return call_openai(system_prompt, user_content)
        except Exception as e:
            logger.warning(f"Provider {provider} failed: {e}")
            last_error = e
            continue

    raise Exception(f"All LLM providers failed. Last error: {last_error}")


def get_provider_status() -> list:
    """Check which providers have API keys configured."""
    statuses = []
    provider_keys = {
        "groq": "GROQ_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
        "openai": "OPENAI_API_KEY",
        "gemini": "GEMINI_API_KEY",
    }
    provider_models = {
        "groq": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        "openrouter": os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3-70b-instruct:free"),
        "openai": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        "gemini": os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
    }
    for provider, key_name in provider_keys.items():
        statuses.append({
            "provider": provider,
            "available": bool(os.getenv(key_name)),
            "model": provider_models[provider],
        })
    return statuses
