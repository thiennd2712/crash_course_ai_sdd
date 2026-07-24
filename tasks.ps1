param(
    [Parameter(Position=0)]
    [string]$Command = "help"
)

switch ($Command) {
    "help" {
        Write-Host "Usage: .\tasks.ps1 <command>"
        Write-Host ""
        Write-Host "Commands:"
        Write-Host "  venv         Create virtual environment and install dependencies"
        Write-Host "  install      Install/update dependencies only"
        Write-Host "  run          Start the app with uvicorn"
        Write-Host "  dev          Start the app in development mode (auto-reload)"
        Write-Host "  test         Run all tests"
        Write-Host "  test-verbose Run all tests with verbose output"
        Write-Host "  fixtures     Regenerate test PDF fixtures"
        Write-Host "  clean        Remove cache and build artifacts"
    }
    "venv" {
        python -m venv .venv
        & .\.venv\Scripts\activate.ps1; pip install -r requirements.txt; pip install fpdf2 pypdf Pillow
    }
    "install" {
        pip install -r requirements.txt
    }
    "run" {
        uvicorn run:app
    }
    "dev" {
        uvicorn run:app --reload
    }
    "test" {
        python -m pytest tests/ -v
    }
    "test-verbose" {
        python -m pytest tests/ -vv --tb=short
    }
    "fixtures" {
        python tests/generate_fixtures.py
    }
    "clean" {
        $dirs = @(
            ".pytest_cache",
            "__pycache__",
            "app\__pycache__",
            "app\extractors\__pycache__",
            "app\routes\__pycache__",
            "app\services\__pycache__",
            "tests\__pycache__"
        )
        foreach ($dir in $dirs) {
            if (Test-Path $dir) {
                Remove-Item -Recurse -Force $dir
                Write-Host "Removed $dir"
            }
        }
    }
    default {
        Write-Host "Unknown command: $Command" -ForegroundColor Red
        Write-Host "Run .\tasks.ps1 help to see available commands."
    }
}
