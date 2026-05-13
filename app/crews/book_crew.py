from __future__ import annotations

from app.crews.agents import build_agents
from app.crews.tasks import build_chapter_tasks, build_planning_tasks
from app.llm.factory import LLMFactory
from app.models import AppConfig, BookBlueprint, ChapterPlan


class BookCrew:
    def __init__(self, config: AppConfig, env: dict[str, str]):
        llm_config = LLMFactory.from_app_config(config, env)
        self.agents = build_agents(config, llm_config)
        self.config = config

    def planning_tasks(self, prompt: str) -> list[dict]:
        return build_planning_tasks(self.agents, prompt)

    def chapter_tasks(self, blueprint: BookBlueprint, chapter: ChapterPlan) -> list[dict]:
        return build_chapter_tasks(self.agents, blueprint, chapter)
