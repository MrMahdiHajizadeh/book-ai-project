from __future__ import annotations

from pathlib import Path

from app.models import ChapterPlan


class ResumeService:
    def chapter_complete(self, project_dir: Path, chapter: ChapterPlan, extension: str) -> bool:
        chapter_dir = project_dir / "chapters" / f"{chapter.chapter_number:03d}"
        return (chapter_dir / f"revised.{extension}").exists()
