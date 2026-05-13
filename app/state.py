from __future__ import annotations

from pathlib import Path

from app.models import BookMemory, RunState
from app.utils.json_io import read_json_model, write_json_model


class ProjectPaths:
    def __init__(self, project_dir: Path):
        self.project_dir = project_dir
        self.input_dir = project_dir / "input"
        self.planning_dir = project_dir / "planning"
        self.chapters_dir = project_dir / "chapters"
        self.manuscript_dir = project_dir / "manuscript"
        self.state_dir = project_dir / "state"
        self.logs_dir = project_dir / "logs"

    def ensure(self) -> None:
        for path in [
            self.project_dir,
            self.input_dir,
            self.planning_dir,
            self.chapters_dir,
            self.manuscript_dir,
            self.state_dir,
            self.logs_dir,
        ]:
            path.mkdir(parents=True, exist_ok=True)

    @property
    def run_state_path(self) -> Path:
        return self.state_dir / "run_state.json"

    @property
    def memory_path(self) -> Path:
        return self.planning_dir / "book_memory.json"


def load_run_state(paths: ProjectPaths, project_id: str) -> RunState:
    if not paths.run_state_path.exists():
        state = RunState(project_id=project_id)
        save_run_state(paths, state)
        return state
    return read_json_model(paths.run_state_path, RunState)


def save_run_state(paths: ProjectPaths, state: RunState) -> None:
    write_json_model(paths.run_state_path, state)


def load_book_memory(paths: ProjectPaths) -> BookMemory:
    if not paths.memory_path.exists():
        memory = BookMemory()
        save_book_memory(paths, memory)
        return memory
    return read_json_model(paths.memory_path, BookMemory)


def save_book_memory(paths: ProjectPaths, memory: BookMemory) -> None:
    write_json_model(paths.memory_path, memory)
