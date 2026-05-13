from __future__ import annotations

from pathlib import Path


def load_prompt(prompt_file: Path) -> str:
    return prompt_file.read_text(encoding="utf-8").strip()
