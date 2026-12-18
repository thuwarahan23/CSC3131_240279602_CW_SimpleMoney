# Tools and Requirements

This is a summary list, not a descriptive list.

| # | Requirement | Tool(s) used | Represented by code? | Evidence in repo |
|---|-------------|--------------|----------------------|------------------|
| 1 | Version control and branching strategy | Git, GitHub | Partly | Feature branches and pull request history, see [GIT_WORKFLOW.md](GIT_WORKFLOW.md) |
| 2 | Continuous integration | GitHub Actions, pytest | Yes | [.github/workflows/ci.yml](.github/workflows/ci.yml), [tests/](tests/) |
| 3 | Deployment | Docker, Docker Compose, PostgreSQL, GHCR | Partly | [Dockerfile.txt](Dockerfile.txt), [docker-compose.yml](docker-compose.yml), [.github/workflows/publish.yml](.github/workflows/publish.yml) |
| 4 | Maintainability | Ruff | Yes | [pyproject.toml](pyproject.toml) |
| 5 | Scalability | Docker Compose (not yet scaled) | No | [docker-compose.yml](docker-compose.yml) |
| 6 | Observability | Prometheus, Grafana, structured JSON logging, /health endpoint | Yes | [main.py](main.py), [monitoring/](monitoring/), [docker-compose.yml](docker-compose.yml) |
| 7 | Security | Dependabot, CodeQL, Trivy, and secret scanning [.env.example](.env.example) | Yes | [.github/dependabot.yml](.github/dependabot.yml), [.github/workflows/codeql.yml](.github/workflows/codeql.yml), [ci.yml](ci.yml) |

---

## Optional -- Tools which you couldn't use and why you couldn't

List every tool you wanted to use but couldn't because of different circumstances e.g. permissions.

| Tool / setting | Purpose | why you couldn't use it |
|----------------|---------|------------------|
| [ ] | [ ] | [ ] |

---


