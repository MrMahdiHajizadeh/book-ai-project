from __future__ import annotations

import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

from app.models import AppConfig
from app.paths import CONFIG_PATH


class ConfigError(RuntimeError):
    """Raised when configuration is invalid."""


def load_config(config_path: Path | None = None) -> AppConfig:
    load_dotenv()
    target = config_path or CONFIG_PATH
    if not target.exists():
        raise ConfigError(f"Config file not found: {target}")

    data = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
    return AppConfig.model_validate(data)


def validate_provider_env(config: AppConfig) -> dict[str, str]:
    api_key = os.getenv(config.provider.api_key_env)
    if not api_key:
        raise ConfigError(
            f"Missing API key env var: {config.provider.api_key_env}. Add it to .env or your shell."
        )

    base_url = os.getenv(config.provider.base_url_env, "https://api.openai.com/v1")
    return {"api_key": api_key, "base_url": base_url}
