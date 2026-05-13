from pathlib import Path

from app.models import AppConfig
from app.services.manuscript_builder import ManuscriptBuilder
from app.services.planner import BookPlanner


def test_manuscript_builder_merges_chapters(tmp_path: Path) -> None:
    config = AppConfig()
    blueprint = BookPlanner(config).build_blueprint("A long nonfiction guide to resilient cities.")
    chapter_dir = tmp_path / "chapters" / "001"
    chapter_dir.mkdir(parents=True)
    (chapter_dir / "revised.md").write_text("# Chapter 1\n\nHello world", encoding="utf-8")
    manuscript = ManuscriptBuilder().build(config, blueprint.model_copy(update={"chapters": blueprint.chapters[:1]}), tmp_path)
    assert manuscript.exists()
    assert "Hello world" in manuscript.read_text(encoding="utf-8")
