@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
  echo [ERROR] Virtual environment not found at .venv\Scripts\python.exe
  echo Create one first with: py -m venv .venv
  exit /b 1
)

if not exist "config\book_builder.yaml" (
  echo [INFO] Copying default config...
  copy /Y "config\book_builder.example.yaml" "config\book_builder.yaml" >nul
)

if not exist ".env" (
  echo [WARN] .env not found. Create it before running.
)

set PROMPT_FILE=prompts\persian_rust_book.md
set PROJECT_DIR=projects\persian-rust-book

if not "%~1"=="" set PROMPT_FILE=%~1
if not "%~2"=="" set PROJECT_DIR=%~2

".venv\Scripts\python.exe" -m app.cli generate --prompt-file "%PROMPT_FILE%" --project "%PROJECT_DIR%"
set EXIT_CODE=%ERRORLEVEL%

if %EXIT_CODE% neq 0 (
  echo [ERROR] Book generation failed with exit code %EXIT_CODE%.
) else (
  echo [OK] Book generation finished.
)

exit /b %EXIT_CODE%
