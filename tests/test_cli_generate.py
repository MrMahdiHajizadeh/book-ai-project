from pathlib import Path

from typer.testing import CliRunner

from app.cli import app


def test_init_creates_config_files(tmp_path: Path, monkeypatch) -> None:
    runner = CliRunner()
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "book_builder.example.yaml").write_text("provider: {}\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text("OPENAI_API_KEY=test\n", encoding="utf-8")

    result = runner.invoke(app, ["init"])
    assert result.exit_code == 0
