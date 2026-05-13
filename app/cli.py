from __future__ import annotations

import logging
import shutil
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from app.config import ConfigError, load_config, validate_provider_env
from app.crews.book_crew import BookCrew
from app.models import AppConfig, BookBlueprint
from app.paths import CONFIG_PATH, ENV_EXAMPLE_PATH, EXAMPLE_CONFIG_PATH
from app.services.chapter_writer import ChapterWriter
from app.services.continuity import ContinuityManager
from app.services.manuscript_builder import ManuscriptBuilder
from app.services.pdf_exporter import PDFExporter
from app.services.planner import BookPlanner
from app.services.prompt_loader import load_prompt
from app.services.resume import ResumeService
from app.services.reviser import Reviser
from app.state import ProjectPaths, load_book_memory, load_run_state, save_book_memory, save_run_state
from app.utils.json_io import read_json_model, write_json_model
from app.utils.logging_utils import configure_logging
from app.utils.word_count import count_words

app = typer.Typer(help="Generate long-form books with CrewAI-style orchestration.")
console = Console()
logger = logging.getLogger(__name__)


@app.command()
def init() -> None:
    """Create starter config assets if they do not already exist."""
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not CONFIG_PATH.exists():
        shutil.copy(EXAMPLE_CONFIG_PATH, CONFIG_PATH)
    env_path = Path(".env")
    if not env_path.exists() and ENV_EXAMPLE_PATH.exists():
        shutil.copy(ENV_EXAMPLE_PATH, env_path)
    console.print("Initialized config assets.")


@app.command("validate-config")
def validate_config_command(config_path: Path = typer.Option(CONFIG_PATH, exists=False)) -> None:
    """Validate config and provider environment."""
    try:
        config = load_config(config_path)
        env = validate_provider_env(config)
    except ConfigError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc

    console.print("Config is valid.")
    console.print(f"Provider base URL: {env['base_url']}")


@app.command()
def generate(
    prompt_file: Path = typer.Option(..., exists=True, readable=True),
    project: Path = typer.Option(...),
    config_path: Path = typer.Option(CONFIG_PATH, exists=False),
) -> None:
    """Run the full planning, writing, and export pipeline."""
    config = _load_validated_config(config_path)
    prompt = load_prompt(prompt_file)
    _run_pipeline(config, project, prompt, allow_resume=config.generation.resume)


@app.command()
def resume(
    project: Path = typer.Option(...),
    config_path: Path = typer.Option(CONFIG_PATH, exists=False),
) -> None:
    """Resume a previously started project."""
    config = _load_validated_config(config_path)
    brief_path = project / "input" / "brief.md"
    if not brief_path.exists():
        console.print("[red]Cannot resume without input/brief.md[/red]")
        raise typer.Exit(code=1)
    _run_pipeline(config, project, brief_path.read_text(encoding="utf-8"), allow_resume=True)


@app.command()
def compile(
    project: Path = typer.Option(...),
    config_path: Path = typer.Option(CONFIG_PATH, exists=False),
) -> None:
    """Rebuild the manuscript and PDF from saved chapter files."""
    config = _load_validated_config(config_path)
    paths = ProjectPaths(project)
    paths.ensure()
    configure_logging(paths.logs_dir / "generation.log")
    blueprint = read_json_model(paths.planning_dir / "blueprint.json", BookBlueprint)
    manuscript_path = ManuscriptBuilder().build(config, blueprint, project)
    _build_pdf(config, blueprint, project, manuscript_path)
    console.print(f"Compiled manuscript: {manuscript_path}")


@app.command()
def status(project: Path = typer.Option(...)) -> None:
    """Show project progress."""
    paths = ProjectPaths(project)
    paths.ensure()
    state = load_run_state(paths, project.name)
    table = Table(title=f"Status for {project.name}")
    table.add_column("Field")
    table.add_column("Value")
    table.add_row("Status", state.status)
    table.add_row("Current step", state.current_step)
    table.add_row("Completed chapters", str(len(state.completed_chapters)))
    table.add_row("Failed chapters", str(len(state.failed_chapters)))
    table.add_row("PDF built", str(state.pdf_built))
    table.add_row("Updated", state.last_updated.isoformat())
    console.print(table)


def _load_validated_config(config_path: Path) -> AppConfig:
    try:
        config = load_config(config_path)
        validate_provider_env(config)
        return config
    except ConfigError as exc:
        console.print(f"[red]{exc}[/red]")
        raise typer.Exit(code=1) from exc


def _run_pipeline(config: AppConfig, project: Path, prompt: str, allow_resume: bool) -> None:
    paths = ProjectPaths(project)
    paths.ensure()
    configure_logging(paths.logs_dir / "generation.log")
    env = validate_provider_env(config)
    crew = BookCrew(config, env)
    logger.info("Crew planning tasks ready: %s", crew.planning_tasks(prompt))

    state = load_run_state(paths, project.name)
    state.touch("planning", "planning")
    save_run_state(paths, state)

    (paths.input_dir / "brief.md").write_text(prompt, encoding="utf-8")

    blueprint_path = paths.planning_dir / "blueprint.json"
    if allow_resume and blueprint_path.exists():
        blueprint = read_json_model(blueprint_path, BookBlueprint)
    else:
        planner = BookPlanner(config)
        blueprint = planner.build_blueprint(prompt)
        planner.save_blueprint(blueprint, paths.planning_dir)
        write_json_model(paths.planning_dir / "chapter_plan.json", blueprint)

    memory = load_book_memory(paths)
    writer = ChapterWriter()
    reviser = Reviser()
    continuity = ContinuityManager()
    resume_service = ResumeService()

    state.touch("writing", "writing")
    save_run_state(paths, state)

    for chapter in blueprint.chapters:
        chapter_dir = paths.chapters_dir / f"{chapter.chapter_number:03d}"
        chapter_dir.mkdir(parents=True, exist_ok=True)
        extension = config.output.chapter_format
        draft_path = chapter_dir / f"draft.{extension}"
        revised_path = chapter_dir / f"revised.{extension}"
        metadata_path = chapter_dir / "metadata.json"
        write_json_model(chapter_dir / "brief.json", chapter)

        if allow_resume and resume_service.chapter_complete(project, chapter, extension):
            if chapter.chapter_number not in state.completed_chapters:
                state.completed_chapters.append(chapter.chapter_number)
                save_run_state(paths, state)
            continue

        logger.info("Chapter tasks ready: %s", crew.chapter_tasks(blueprint, chapter))
        draft = writer.generate_draft(blueprint, chapter, memory)
        draft_path.write_text(draft, encoding="utf-8")

        revised = reviser.revise(draft)
        revised_path.write_text(revised, encoding="utf-8")

        memory = continuity.update_memory(memory, chapter, revised)
        save_book_memory(paths, memory)

        metadata = {
            "chapter_number": chapter.chapter_number,
            "title": chapter.title,
            "target_words": chapter.target_words,
            "actual_words": count_words(revised),
            "status": "revised",
        }
        metadata_path.write_text(__import__("json").dumps(metadata, indent=2), encoding="utf-8")

        if chapter.chapter_number not in state.completed_chapters:
            state.completed_chapters.append(chapter.chapter_number)
        save_run_state(paths, state)

    state.touch("compiling", "compiling")
    save_run_state(paths, state)
    manuscript_path = ManuscriptBuilder().build(config, blueprint, project)
    if config.output.build_pdf:
        _build_pdf(config, blueprint, project, manuscript_path)
        state.pdf_built = True
    state.touch("done", "completed")
    save_run_state(paths, state)
    console.print(f"Generation complete. Manuscript: {manuscript_path}")


def _build_pdf(config: AppConfig, blueprint: BookBlueprint, project: Path, manuscript_path: Path) -> None:
    pdf_path = project / "manuscript" / config.output.pdf_filename
    html_path = project / "manuscript" / config.output.html_filename
    PDFExporter().export(manuscript_path, pdf_path, html_path, blueprint.title_working)
