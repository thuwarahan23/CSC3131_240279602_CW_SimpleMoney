# CSC3131_240279602_CW_SimpleMoney
Spending Tracker for CSC3131 coursework, Thuwarahan Nanthasuthan.

Copy .env.example to .env and set your own password.

# Simple Money

This app has been developed for the CSC3131 DevOps Module. It demonstrates DevOps practices across the software lifecycle
Simple Money is a small personal finance API that lets a user record accounts, categorise transactions, and view a monthly spending summary.


## Features
- Accounts (current, savings) with an opening balance.
- Categories and transactions, with amounts stored as integer pence to avoid floating-point errors.
- Balances are calculated from transactions rather than stored.
- A monthly summary of spending per category.
- Health check and Prometheus metrics endpoints.

## Architecture
| Tier | Technology |
|---|---|
| API | Python 3.12, FastAPI, SQLModel |
| Database | PostgreSQL 16 (SQLite for local tests) |
| Migrations | Alembic, run as a separate one-shot job |
| Monitoring | Prometheus and Grafana |
| Packaging | Docker and Docker Compose |
| Hosting | Azure App Service (container) with Azure Database for PostgreSQL |

Docker Compose runs the database, a migration job, the API, Prometheus and Grafana together. In the cloud, the image is published to GitHub Container Registry (GHCR) and pulled by Azure App Service.

## Run locally

Requirements: Docker Desktop.

1. Copy `.env.example` to `.env` and choose values for each variable. The `.env` file is git-ignored and must never be committed.
2. Start everything:
   ```
   docker compose up --build
   ```
3. Open:
   - API documentation: http://localhost:8000/docs
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3000

To remove the containers and the database volume, run `docker compose down -v`.

## Development

Requirements: Python 3.12 and [uv](https://docs.astral.sh/uv/).

```
uv sync                          # install dependencies from the lock file
uv run fastapi dev               # run the API locally with SQLite
uv run pytest                    # run the tests
uv run ruff check .              # lint
uv run ruff format .             # format
uv run alembic upgrade head      # apply database migrations
uv run pre-commit install        # run checks automatically before each commit
```

Tests use a temporary in-memory database, so they never touch real data.

### Project layout

```
main.py             API, models and endpoints
tests/              pytest suite
migrations/         Alembic migration scripts
monitoring/         Prometheus and Grafana configuration
.github/workflows/  CI, security scanning, publishing and deployment
docs/evidence/      screenshots of the deployed system
```

## API overview

| Method and path | Purpose |
|---|---|
| `GET /health` | Health check used by the platform |
| `POST /categories`, `GET /categories` | Create and list categories |
| `POST /accounts`, `GET /accounts` | Create and list accounts |
| `GET /accounts/{id}/balance` | Opening balance plus the sum of its transactions |
| `POST /transactions`, `GET /transactions` | Record and list transactions |
| `GET /summary?month=YYYY-MM` | Total per category for a month |
| `GET /metrics` | Prometheus metrics |

## CI/CD pipeline

| Workflow | When it runs | What it does |
|---|---|---|
| `ci.yml` | Pull requests and pushes to `main` | Ruff lint and format check, migration check, pytest, Docker build and Trivy image scan |
| `codeql.yml` | Pull requests, pushes to `main`, weekly | CodeQL static analysis of the Python code |
| `publish.yml` | Pushes to `main` | Builds the image, pushes it to GHCR tagged with the commit SHA and `latest`, then triggers the Azure deployment and waits for `/health` |

Branch protection on `main` requires a pull request and passing checks before merging. Dependabot opens weekly update pull requests for Python packages, GitHub Actions and the Docker base image.

The deploy job is controlled by the `DEPLOY_ENABLED` repository variable. It is set to `false` while the Azure resources are not running, so merges do not fail.

## Security

- Secrets live in a git-ignored `.env` file locally and in GitHub or Azure settings in the cloud. Only `.env.example` is committed.
- Dependabot, CodeQL, Trivy and GitHub secret scanning run automatically.
- The Docker image applies operating system security patches at build time.
- The pre-commit configuration blocks accidentally committed private keys.
- Logs record identifiers only and never amounts or descriptions.

## Observability

- Structured JSON logs
- Prometheus metrics at `/metrics`, including a custom counter of transactions created
- A Grafana dashboard for request rate, latency, errors and transactions created
- A `/health` endpoint, used by Azure to check that the app is working

<!-- TODO (Tuesday): add a Scalability section covering Nginx, replicas and the k6 load test results. -->
<!-- TODO (Tuesday): add login and JWT details to Features and Security if implemented. -->

## Evidence

Screenshots of the deployed system are in [`docs/evidence/`](docs/evidence/):

- Azure resources and cost summary
- Live API documentation and responses
- GitHub Actions run with the deploy job
- Azure deployment log showing the new image being pulled
- Grafana dashboard
- Branch protection and security scan results

## Project documents

- [TOOLS.md](TOOLS.md): tools used for each DevOps requirement
- [GIT_WORKFLOW.md](GIT_WORKFLOW.md): branches and pull requests to review
- [CONTRIBUTING.md](CONTRIBUTING.md): how to contribute
