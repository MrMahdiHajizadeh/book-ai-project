from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT_DIR / "config" / "book_builder.yaml"
EXAMPLE_CONFIG_PATH = ROOT_DIR / "config" / "book_builder.example.yaml"
ENV_EXAMPLE_PATH = ROOT_DIR / ".env.example"
