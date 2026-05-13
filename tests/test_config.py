import os
from pathlib import Path

from app.config import load_config, validate_provider_env


def test_load_config(tmp_path: Path) -> None:
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        """
provider:
  api_key_env: TEST_API_KEY
  base_url_env: TEST_BASE_URL
generation:
  target_pages: 1000
output:
  project_root: projects
""",
        encoding="utf-8",
    )
    config = load_config(config_file)
    assert config.provider.api_key_env == "TEST_API_KEY"
    assert config.generation.target_pages == 1000


def test_validate_provider_env(tmp_path: Path, monkeypatch) -> None:
    config_file = tmp_path / "config.yaml"
    config_file.write_text("provider:\n  api_key_env: TEST_API_KEY\n  base_url_env: TEST_BASE_URL\n", encoding="utf-8")
    monkeypatch.setenv("TEST_API_KEY", "secret")
    monkeypatch.setenv("TEST_BASE_URL", "https://example.test/v1")
    config = load_config(config_file)
    env = validate_provider_env(config)
    assert env["api_key"] == "secret"
    assert env["base_url"] == "https://example.test/v1"
