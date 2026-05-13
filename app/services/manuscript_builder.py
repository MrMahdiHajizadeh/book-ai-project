from __future__ import annotations

from pathlib import Path

from app.models import AppConfig, BookBlueprint


class ManuscriptBuilder:
    def build(self, config: AppConfig, blueprint: BookBlueprint, project_dir: Path) -> Path:
        manuscript_dir = project_dir / "manuscript"
        manuscript_dir.mkdir(parents=True, exist_ok=True)
        manuscript_path = manuscript_dir / config.output.merged_manuscript_filename

        lines = [
            f"# {blueprint.title_working}",
            "",
            f"Target pages: {blueprint.target_pages}",
            "",
            "## Table of Contents",
            "",
        ]
        for chapter in blueprint.chapters:
            lines.append(f"- Chapter {chapter.chapter_number}: {chapter.title}")
        lines.append("")

        for chapter in blueprint.chapters:
            chapter_file = project_dir / "chapters" / f"{chapter.chapter_number:03d}" / f"revised.{config.output.chapter_format}"
            if chapter_file.exists():
                lines.append(chapter_file.read_text(encoding="utf-8"))
                lines.append("\n\\newpage\n")

        manuscript_path.write_text("\n".join(lines), encoding="utf-8")
        return manuscript_path
