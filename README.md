# Book AI

A CrewAI-based CLI system that plans, writes, revises, resumes, and exports very large books from a user brief.

## Features
- Multi-agent orchestration with planner, outliner, writer, reviser, and continuity agents
- 1000+ page targeting through page-to-word planning
- Configurable API key and base URL for OpenAI-compatible providers
- Resumable chapter-by-chapter generation pipeline
- Markdown manuscript assembly and PDF export

## Quick start
1. Create a virtual environment and install dependencies.
2. Copy `config/book_builder.example.yaml` to `config/book_builder.yaml`.
3. Copy `.env.example` to `.env` and fill in your credentials.
4. Add your book brief to a prompt file.
5. Run:
   ```bash
   python -m app.cli init
   python -m app.cli validate-config
   python -m app.cli generate --prompt-file prompts/example_book_prompt.md --project projects/my-book
   ```

## CLI commands
- `python -m app.cli init`
- `python -m app.cli validate-config`
- `python -m app.cli generate --prompt-file <file> --project <dir>`
- `python -m app.cli resume --project <dir>`
- `python -m app.cli compile --project <dir>`
- `python -m app.cli status --project <dir>`

## Notes
- WeasyPrint is used first for PDF generation. If unavailable, the exporter falls back to ReportLab.
- The system stores all generated artifacts under the chosen project folder.
- CrewAI is used as the orchestration layer, while application services handle state, files, and retries.
