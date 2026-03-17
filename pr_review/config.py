"""Configuration loading for PR review tool.

Loads defaults from config.json, API keys from .env.local,
and allows env var overrides for all settings.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root is one level up from this file's directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_config() -> dict:
    """Load merged configuration from config.json, .env.local, and env vars.

    Priority (highest wins): env vars > .env.local > config.json
    """
    # Load .env.local for API keys
    env_path = PROJECT_ROOT / ".env.local"
    if env_path.exists():
        load_dotenv(env_path)

    # Load config.json defaults
    config_path = PROJECT_ROOT / "config.json"
    if config_path.exists():
        with open(config_path) as f:
            config = json.load(f)
    else:
        config = {}

    # Apply env var overrides
    if os.environ.get("REVIEW_MODELS"):
        config["review_models"] = [
            m.strip() for m in os.environ["REVIEW_MODELS"].split(",")
        ]

    if os.environ.get("SYNTHESIS_MODEL"):
        config["synthesis_model"] = os.environ["SYNTHESIS_MODEL"]

    if os.environ.get("REVIEW_TEMPERATURE"):
        config["temperature"] = float(os.environ["REVIEW_TEMPERATURE"])

    if os.environ.get("REVIEW_MAX_TOKENS"):
        config["max_tokens"] = int(os.environ["REVIEW_MAX_TOKENS"])

    if os.environ.get("OLLAMA_API_BASE"):
        config["ollama_api_base"] = os.environ["OLLAMA_API_BASE"]

    # Set OLLAMA_API_BASE in environment so LiteLLM picks it up
    if config.get("ollama_api_base"):
        os.environ["OLLAMA_API_BASE"] = config["ollama_api_base"]

    # Ensure defaults exist
    config.setdefault("review_models", ["ollama_chat/phi4"])
    config.setdefault("synthesis_model", "ollama_chat/phi4")
    config.setdefault("temperature", 0.3)
    config.setdefault("max_tokens", 4096)

    return config
