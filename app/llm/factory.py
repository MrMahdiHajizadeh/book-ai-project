from __future__ import annotations

import os
from typing import Any

from app.llm.provider_config import LLMConfig
from app.models import AppConfig


class MockLLM:
    """Fallback model used when CrewAI or provider SDK wiring is unavailable."""

    def __init__(self, config: LLMConfig):
        self.config = config

    def complete(self, prompt: str) -> str:
        return prompt


class LLMFactory:
    @staticmethod
    def from_app_config(config: AppConfig, env: dict[str, str]) -> LLMConfig:
        return LLMConfig(
            api_key=env["api_key"],
            base_url=env["base_url"],
            model=config.provider.model,
            temperature=config.provider.temperature,
            timeout_seconds=config.provider.timeout_seconds,
            max_retries=config.provider.max_retries,
        )

    @staticmethod
    def create_crewai_llm(llm_config: LLMConfig, model_name: str | None = None) -> Any:
        chosen_model = model_name or llm_config.model
        try:
            from crewai import LLM

            return LLM(
                model=chosen_model,
                api_key=llm_config.api_key,
                base_url=llm_config.base_url,
                temperature=llm_config.temperature,
                timeout=llm_config.timeout_seconds,
            )
        except Exception:
            return MockLLM(llm_config.model_copy(update={"model": chosen_model}))

    @staticmethod
    def provider_summary(config: AppConfig) -> dict[str, str]:
        return {
            "api_key_env": config.provider.api_key_env,
            "base_url_env": config.provider.base_url_env,
            "default_base_url": os.getenv(config.provider.base_url_env, "https://api.openai.com/v1"),
        }
