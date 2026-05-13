from __future__ import annotations

from pydantic import BaseModel


class LLMConfig(BaseModel):
    api_key: str
    base_url: str
    model: str
    temperature: float
    timeout_seconds: int
    max_retries: int
