# Tools and Requirements

This is a summary list, not a descriptive list.

| # | Requirement | Tool(s) used | Represented by code? | Evidence in repo |
|---|-------------|--------------|----------------------|------------------|
| 1 | Version control and branching strategy | Git, GitHub | Partly | Feature branches and PR history, see [CONTRIBUTING.md](CONTRIBUTING.md), [GIT_WORKFLOW.md](GIT_WORKFLOW.md) |
| 2 | Continuous integration | GitHub Actions, pytest, Ruff | Yes | [.github/workflows/ci.yml](.github/workflows/ci.yml), [tests/](tests/), [pyproject.toml](pyproject.toml) |
| 3 | Deployment | Docker, Docker Compose, PostgreSQL, GHCR, Alembic, Azure | Yes | [Dockerfile](Dockerfile), [docker-compose.yml](docker-compose.yml), [migrations/](migrations/), [.github/workflows/publish.yml](.github/workflows/publish.yml) |
| 4 | Maintainability | Ruff, pre-commit | Yes | [pyproject.toml](pyproject.toml), [CONTRIBUTING.md](CONTRIBUTING.md) |
| 5 | Scalability | Docker Compose, Nginx, k6 | Yes | [docker-compose.yml](docker-compose.yml), [nginx.conf](nginx.conf), [loadtest.js](loadtest.js), [docs/evidence/](docs/evidence/) |
| 6 | Observability | Prometheus, Grafana, structured JSON logging, /health endpoint | Yes | [main.py](main.py), [monitoring/](monitoring/), [docker-compose.yml](docker-compose.yml) |
| 7 | Security | Dependabot, CodeQL, Trivy, secret scanning, /metrics 403 endpoint | Yes | [.github/dependabot.yml](.github/dependabot.yml), [.github/workflows/codeql.yml](.github/workflows/codeql.yml), [.github/workflows/ci.yml](.github/workflows/ci.yml), [.env.example](.env.example) |

---

## Optional -- Tools which you couldn't use and why you couldn't

List every tool you wanted to use but couldn't because of different circumstances e.g. permissions.

| Tool / setting | Purpose | why you couldn't use it |
|----------------|---------|------------------|
| `winget` k6 | local load testing | missing on winget; ran `grafana/k6` in Docker |
| `Invoke-WebRequest` | quick checks | PS 5.1 prompt; used `curl.exe` |
| Azure OIDC | keyless deploy | webhook was quicker |
| JWT auth | login | cut for time |

---
