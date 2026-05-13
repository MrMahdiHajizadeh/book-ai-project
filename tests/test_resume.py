from pathlib import Path

from app.models import ChapterPlan
from app.services.resume import ResumeService


def test_resume_detects_completed_chapter(tmp_path: Path) -> None:
    chapter = ChapterPlan(
        chapter_number=1,
        title="Start",
        summary="Summary",
        target_words=1000,
        part="Part 1",
        section_briefs=[],
    )
    chapter_dir = tmp_path / "chapters" / "001"
    chapter_dir.mkdir(parents=True)
    (chapter_dir / "revised.md").write_text("done", encoding="utf-8")
    assert ResumeService().chapter_complete(tmp_path, chapter, "md")
