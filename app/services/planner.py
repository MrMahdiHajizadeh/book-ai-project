from __future__ import annotations

import math
import re
from pathlib import Path

from app.models import AppConfig, BookBlueprint, ChapterPlan, PartPlan, SectionBrief
from app.utils.json_io import write_json_model


class BookPlanner:
    def __init__(self, config: AppConfig):
        self.config = config

    def build_blueprint(self, prompt: str) -> BookBlueprint:
        settings = self.config.generation
        target_words = settings.target_pages * settings.words_per_page
        ideal_chapters = max(
            settings.min_chapters,
            min(settings.max_chapters, math.ceil(target_words / (settings.section_size_words * settings.sections_per_chapter))),
        )
        chapters_per_part = 8
        part_count = math.ceil(ideal_chapters / chapters_per_part)
        title = self._derive_title(prompt)
        chapter_target = math.ceil(target_words / ideal_chapters)
        section_target = math.ceil(chapter_target / settings.sections_per_chapter)

        chapters: list[ChapterPlan] = []
        parts: list[PartPlan] = []
        for part_index in range(part_count):
            start_chapter = part_index * chapters_per_part + 1
            end_chapter = min(ideal_chapters, (part_index + 1) * chapters_per_part)
            chapter_numbers = list(range(start_chapter, end_chapter + 1))
            parts.append(
                PartPlan(
                    name=f"Part {part_index + 1}",
                    summary=f"Escalate the central premise through chapters {start_chapter}-{end_chapter}.",
                    chapter_numbers=chapter_numbers,
                )
            )
            for chapter_number in chapter_numbers:
                sections = [
                    SectionBrief(
                        heading=f"Section {chapter_number}.{section_index + 1}",
                        summary=f"Advance chapter {chapter_number} with a focused beat tied to the main brief.",
                        target_words=section_target,
                    )
                    for section_index in range(settings.sections_per_chapter)
                ]
                chapters.append(
                    ChapterPlan(
                        chapter_number=chapter_number,
                        title=f"Chapter {chapter_number}: {self._chapter_focus(prompt, chapter_number)}",
                        summary=f"Deliver a major progression for chapter {chapter_number} based on the user brief.",
                        target_words=chapter_target,
                        part=f"Part {part_index + 1}",
                        dependencies=[chapter_number - 1] if chapter_number > 1 else [],
                        continuity_requirements=["Maintain consistent tone and recurring motifs."],
                        section_briefs=sections,
                    )
                )

        return BookBlueprint(
            title_working=title,
            preset=settings.preset,
            target_pages=settings.target_pages,
            target_words=target_words,
            audience="General readers",
            tone="Immersive and expansive" if settings.preset == "fiction" else "Authoritative and engaging",
            summary=prompt,
            parts=parts,
            chapters=chapters,
            global_constraints=[
                f"Target at least {settings.target_pages} pages.",
                "Preserve continuity across all chapters.",
                "Build section outputs that can be merged into a print-style manuscript.",
            ],
        )

    def save_blueprint(self, blueprint: BookBlueprint, planning_dir: Path) -> None:
        write_json_model(planning_dir / "blueprint.json", blueprint)
        write_json_model(planning_dir / "outline.json", blueprint)

    @staticmethod
    def _derive_title(prompt: str) -> str:
        words = re.findall(r"[A-Za-z0-9']+", prompt)
        stem = " ".join(words[:6]).strip()
        return stem.title() or "Untitled Book"

    @staticmethod
    def _chapter_focus(prompt: str, chapter_number: int) -> str:
        keywords = re.findall(r"[A-Za-z0-9']+", prompt.lower())[:5]
        token = keywords[chapter_number % len(keywords)] if keywords else "development"
        return token.title()
