# Contributing to open-RAG

Thanks for helping improve open-RAG. Contributions should keep the framework modular, typed, understandable, and testable.

## Before opening a pull request

1. Check the README and roadmap so the change fits the project's current scope.
2. For a substantial design change, open an issue first to discuss the interface and trade-offs.
3. Keep pull requests focused and describe what changed, why it changed, and how it was checked.

## Development setup

Use Python 3.12 or newer. From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,pdf]"
```

On macOS or Linux, create the environment with `python3.12 -m venv .venv` and activate it with `source .venv/bin/activate`.

## Code expectations

- Add type hints to public functions and data structures.
- Keep provider-specific code behind small interfaces when those integrations are introduced.
- Avoid adding a dependency when the standard library or an existing dependency is enough.
- Do not commit credentials, local environment files, generated artifacts, or real user data.
- Add or update tests for behavior that the change implements. Tests should not require live model, database, or cloud credentials.
- Explain non-obvious choices in docstrings or project documentation.
- Do not add placeholder code that presents an unimplemented feature as usable.

## Checks

Run these commands before submitting:

```bash
python -m pytest
ruff check .
ruff format --check .
```

The GitHub Actions workflow runs the same checks on supported Python versions.

## Pull requests

Include a concise summary, relevant issue link, test and lint results, and any compatibility or migration notes. Keep documentation aligned with the behavior that is actually implemented.
