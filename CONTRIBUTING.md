# Contributing to Simple Money

## Setup
Follow "Development" in the README, then run `uv run pre-commit install`.

## Workflow
1. Branch from `main` as `feature/...`, `fix/...`, `docs/...` or `chore/...`
2. Make small commits with clear imperative messages, for example `Add balance endpoint`
3. Run `uv run pytest` and `uv run ruff check .` before pushing
4. Open a pull request describing what changed and how you tested it
5. Merge once CI is green. `main` is protected, so direct pushes are blocked

## Standards
- Ruff handles formatting and linting
- Comments explain why, in plain, professional and inclusive language
- Add or update tests for any behaviour you change

## Secrets
Never commit credentials. Use `.env` (git-ignored) and copy `.env.example` for the variable names.

## Database changes
Change the models, run `uv run alembic revision --autogenerate -m "message"`, and review the generated migration before committing.
