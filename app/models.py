from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ProviderSettings(BaseModel):
    api_key_env: str = "OPENAI_API_KEY"
    base_url_env: str = "OPENAI_BASE_URL"
    model: str = "gpt-4.1"
    planner_model: str = "gpt-4.1"
    writer_model: str = "gpt-4.1"
    revision_model: str = "gpt-4.1-mini"
    temperature: float = 0.8
    timeout_seconds: int = 120
    max_retries: int = 3


class GenerationSettings(BaseModel):
    preset: Literal["fiction", "nonfiction"] = "fiction"
    target_pages: int = 1000
    words_per_page: int = 275
    min_chapters: int = 40
    max_chapters: int = 80
    section_size_words: int = 1200
    sections_per_chapter: int = 4
    resume: bool = True
    chapter_target_tolerance: float = 0.15


class OutputSettings(BaseModel):
    project_root: str = "projects"
    chapter_format: Literal["md", "txt"] = "md"
    build_pdf: bool = True
    pdf_filename: str = "book.pdf"
    merged_manuscript_filename: str = "manuscript.md"
    html_filename: str = "manuscript.html"


class AppConfig(BaseModel):
    provider: ProviderSettings = Field(default_factory=ProviderSettings)
    generation: GenerationSettings = Field(default_factory=GenerationSettings)
    output: OutputSettings = Field(default_factory=OutputSettings)


class SectionBrief(BaseModel):
    heading: str
    summary: str
    target_words: int


class ChapterPlan(BaseModel):
    chapter_number: int
    title: str
    summary: str
    target_words: int
    part: str
    dependencies: list[int] = Field(default_factory=list)
    continuity_requirements: list[str] = Field(default_factory=list)
    section_briefs: list[SectionBrief] = Field(default_factory=list)


class PartPlan(BaseModel):
    name: str
    summary: str
    chapter_numbers: list[int]


class BookBlueprint(BaseModel):
    title_working: str
    preset: Literal["fiction", "nonfiction"]
    target_pages: int
    target_words: int
    audience: str
    tone: str
    summary: str
    parts: list[PartPlan]
    chapters: list[ChapterPlan]
    global_constraints: list[str] = Field(default_factory=list)


class ChapterArtifact(BaseModel):
    chapter_number: int
    title: str
    draft_path: str | None = None
    revised_path: str | None = None
    word_count: int = 0
    status: Literal["pending", "drafted", "revised"] = "pending"


class BookMemory(BaseModel):
    chapter_summaries: list[str] = Field(default_factory=list)
    continuity_notes: list[str] = Field(default_factory=list)
    entities: list[str] = Field(default_factory=list)
    unresolved_threads: list[str] = Field(default_factory=list)


class RunState(BaseModel):
    project_id: str
    status: Literal["idle", "planning", "writing", "compiling", "completed", "failed"] = "idle"
    current_step: str = "not_started"
    completed_chapters: list[int] = Field(default_factory=list)
    failed_chapters: list[int] = Field(default_factory=list)
    pdf_built: bool = False
    last_updated: datetime = Field(default_factory=datetime.utcnow)

    def touch(self, step: str, status: str | None = None) -> None:
        self.current_step = step
        if status:
            self.status = status
        self.last_updated = datetime.utcnow()
