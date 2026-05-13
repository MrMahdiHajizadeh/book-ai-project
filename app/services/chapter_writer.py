from __future__ import annotations

from textwrap import dedent

from app.models import BookBlueprint, BookMemory, ChapterPlan


class ChapterWriter:
    def generate_draft(self, blueprint: BookBlueprint, chapter: ChapterPlan, memory: BookMemory) -> str:
        lines = [f"# {chapter.title}", "", chapter.summary, ""]
        for section in chapter.section_briefs:
            lines.extend(
                [
                    f"## {section.heading}",
                    "",
                    self._section_text(blueprint, chapter, section.summary, memory),
                    "",
                ]
            )
        return "\n".join(lines).strip() + "\n"

    def _section_text(self, blueprint: BookBlueprint, chapter: ChapterPlan, summary: str, memory: BookMemory) -> str:
        memory_hint = memory.chapter_summaries[-1] if memory.chapter_summaries else "Begin by establishing the core promise of the book."
        return dedent(
            f"""
            This section expands {blueprint.title_working} in {chapter.part}. It follows the brief: {summary}
            Build on prior continuity: {memory_hint}
            Emphasize the manuscript tone: {blueprint.tone}.
            Add concrete detail, transitions, and enough depth to support a long-form book structure.
            """
        ).strip()
