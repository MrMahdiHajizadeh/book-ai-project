from __future__ import annotations

from app.models import BookMemory, ChapterPlan


class ContinuityManager:
    def update_memory(self, memory: BookMemory, chapter: ChapterPlan, revised_text: str) -> BookMemory:
        memory.chapter_summaries.append(f"Chapter {chapter.chapter_number}: {chapter.summary}")
        memory.continuity_notes.append(f"Keep references from {chapter.title} aligned in later chapters.")
        if chapter.title not in memory.entities:
            memory.entities.append(chapter.title)
        if chapter.chapter_number < 5:
            memory.unresolved_threads.append(f"Resolve setup introduced in {chapter.title}.")
        return memory
