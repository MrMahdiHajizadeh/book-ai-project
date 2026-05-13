from __future__ import annotations

from typing import Any

from app.llm.factory import LLMFactory
from app.llm.provider_config import LLMConfig
from app.models import AppConfig


class AgentBundle(dict):
    pass


def build_agents(config: AppConfig, llm_config: LLMConfig) -> AgentBundle:
    try:
        from crewai import Agent

        orchestrator = Agent(
            role="Book Orchestrator",
            goal="Plan and coordinate the generation of a 1000+ page book.",
            backstory="An expert architect of long-form books who breaks huge writing jobs into reliable stages.",
            llm=LLMFactory.create_crewai_llm(llm_config, config.provider.planner_model),
            verbose=True,
        )
        writer_role = "Fiction Writer" if config.generation.preset == "fiction" else "Nonfiction Writer"
        writer = Agent(
            role=writer_role,
            goal="Write strong chapter drafts that follow the orchestrator plan.",
            backstory="A disciplined long-form writer who can deliver sectioned chapter manuscripts.",
            llm=LLMFactory.create_crewai_llm(llm_config, config.provider.writer_model),
            verbose=True,
        )
        reviser = Agent(
            role="Book Reviser",
            goal="Improve clarity, flow, and continuity while preserving intent.",
            backstory="A careful editor who strengthens draft prose for long manuscripts.",
            llm=LLMFactory.create_crewai_llm(llm_config, config.provider.revision_model),
            verbose=True,
        )
        continuity = Agent(
            role="Continuity Editor",
            goal="Track consistency across the full book.",
            backstory="A detail-focused editor who remembers entities, terms, and unresolved threads.",
            llm=LLMFactory.create_crewai_llm(llm_config, config.provider.revision_model),
            verbose=True,
        )
        return AgentBundle(
            orchestrator=orchestrator,
            writer=writer,
            reviser=reviser,
            continuity=continuity,
        )
    except Exception:
        return AgentBundle(
            orchestrator={"role": "Book Orchestrator"},
            writer={"role": "Writer"},
            reviser={"role": "Reviser"},
            continuity={"role": "Continuity"},
        )
