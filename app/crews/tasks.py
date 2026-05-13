from __future__ import annotations

from typing import Any

from app.models import BookBlueprint, ChapterPlan


def build_planning_tasks(agents: dict[str, Any], prompt: str) -> list[dict[str, Any]]:
    return [
        {
            "agent": agents["orchestrator"],
            "description": f"Create a full long-book plan for this brief: {prompt}",
            "expected_output": "A detailed blueprint and chapter plan.",
        }
    ]


def build_chapter_tasks(agents: dict[str, Any], blueprint: BookBlueprint, chapter: ChapterPlan) -> list[dict[str, Any]]:
    return [
        {
            "agent": agents["writer"],
            "description": f"Draft chapter {chapter.chapter_number} for {blueprint.title_working}",
            "expected_output": "A complete sectioned chapter draft.",
        },
        {
            "agent": agents["reviser"],
            "description": f"Revise chapter {chapter.chapter_number} to improve flow and polish.",
            "expected_output": "A revised chapter draft.",
        },
    ]
