# StudyFlow - MIS2001 Individual Assignment 3

A course task planner: add a task, assign a course and due date, mark it complete,
filter by status, and delete it. Data survives an application restart.

## Step 1: run without Docker

Requires Python 3.12+ (tested on Windows with Python 3.12).
From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
.\.venv\Scripts\python.exe backend/app.py
```

In another terminal:

```powershell
.\.venv\Scripts\python.exe scripts/local_server.py
```

Open http://localhost:8080. The frontend runs on port 8080 and proxies `/api/`
to the Flask backend on port 5000. SQLite (`studyflow.db` in the current working
directory) provides the zero-setup local database. Run both commands from the
repository root. Linux/macOS: use `.venv/bin/python` instead.

## Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Tests cover CRUD, persistence after reopening the app, invalid fields, dates,
types, malformed JSON, and missing records. No real user data is changed.

## Scope

This is a local single-user teaching application. It has no authentication.
Do not expose it publicly or store sensitive data. The Docker version separates
the web frontend, API, and PostgreSQL database into three services.

## Step 2: GitHub access

Push the Step 1 `main` branch first. In the repository Settings > Collaborators,
invite the instructor `baozhuolan@cuhk.edu.cn` and TA `xiasijie@cuhk.edu.cn`.
Confirm that they have access before the deadline. A public repository does not
replace the explicit collaborator requirement. Invitations require the owner's
action/authorization; this project does not send emails or invitations itself.

## Step 3: containerized architecture

```text
Browser -> 127.0.0.1:8080 -> frontend (Nginx:80)
                             | /api/*
                             v
                          backend (Gunicorn + Flask:5000)
                             | SQLAlchemy + psycopg
                             v
                          db (PostgreSQL:5432) -> postgres_data volume
```

Only the frontend is published to the host. Docker DNS resolves `backend` and
`db`. The API owns validation and database operations; the browser never receives
database credentials. Health checks gate service startup. The database image is
the official PostgreSQL image, so no custom database Dockerfile is needed.

Requires Docker Desktop running Linux containers with Docker Compose v2.
From a clean clone:

```powershell
Copy-Item .env.example .env
docker compose up -d --build --wait --wait-timeout 180
```

Linux/macOS: use `cp .env.example .env`. Open http://localhost:8080.
The example password is only for this isolated teaching demo. If replacing it,
use letters and numbers to avoid URL escaping issues. Never commit `.env`.
Port 8080 must be free; set `APP_PORT=8081` in `.env` if needed and open that port.
No cloud account, GPU, external database or GitHub secret is needed for this path.

```powershell
docker compose ps
docker compose logs --tail 100
python scripts/smoke.py
python scripts/smoke.py --phase seed
docker compose down
docker compose up -d --wait --wait-timeout 180
python scripts/smoke.py --phase verify
```

For another port, pass `--base http://localhost:8081` to smoke.py.
`down` preserves tasks; `down -v` permanently deletes this project's database.
Changing POSTGRES_PASSWORD after initialization does not change the stored
database password: alter it inside PostgreSQL or intentionally reset the demo
volume after backing up needed data.

### Required Pull Request history

The local repository contains a Step 1 baseline on `main` and a separate
`feat/containerization` branch. Publish both, open a Pull Request from that branch
to `main`, review the files and checks, and merge the PR. Do not simply upload all
files to `main`: that would lose the required PR evidence. Local commits alone
are not GitHub PR history.

## Step 4: automation

`.github/workflows/ci.yml` runs on PRs to main, pushes to main, and manual dispatch.
It executes API tests, builds the frontend/backend images, starts all three
services on an Ubuntu runner, tests the actual HTTP path, recreates the deployment
without deleting its volume, verifies persistence, and uploads service logs.
The `integration` environment is disposable and is removed at job end. This
demonstrates deployment verification, but does not provide a permanent website.

For a persistent local server, `.github/workflows/deploy.yml` is an optional
manual deployment workflow. Register a **trusted Linux self-hosted GitHub runner**
with label `course-deploy`, install Docker Compose and Python 3, and create the
GitHub environment `local-demo` with secret `DB_PASSWORD` (letters/numbers only).
Run it from `main` after the CI check is green. It leaves all three services
running and records a smoke test. Keep the runner dedicated to this trusted
repository; do not run untrusted PR code on it. This optional path is not
configured automatically and has no successful run until actually executed.

### Evidence to collect before submission

1. Repository URL and collaborator access for both course staff.
2. Merged containerization PR URL with file changes visible.
3. Green CI Actions run URL, including the deployment/persistence job.
4. If using persistent deployment, its green run URL and deployment screenshot.
5. A clean-clone deployment check and screenshot of the app at localhost.
6. Enter the requested GitHub information on the course submission page.

The assignment is graded through GitHub. A ZIP, local Git history, workflow YAML,
or local test log does not replace real remote PR and Actions records.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Database readiness |
| GET | /api/tasks | List tasks |
| POST | /api/tasks | Create (`title`, optional `course`, `due`, `done`) |
| PATCH | /api/tasks/{id} | Update supplied task fields |
| DELETE | /api/tasks/{id} | Delete a task |

Title: 1-120 characters; course: 1-40; due: empty or ISO `YYYY-MM-DD`;
done: JSON boolean. Malformed data returns JSON errors. UI text uses textContent
so user task names are not interpreted as HTML.

## References

- Assignment source: MIS2001 Individual Assignment No. 3, supplied course PDF.
- Docker Compose startup order: https://docs.docker.com/compose/how-tos/startup-order/
- GitHub workflow syntax: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- GitHub self-hosted runners: https://docs.github.com/en/actions/hosting-your-own-runners

## Repository layout

`main` holds the Step 1 baseline: a Flask API with SQLite plus a small static
frontend served by a Python proxy, both started directly on the host. The
`feat/containerization` branch adds Step 3 containerization and the Step 4
workflows, and is merged through a Pull Request so the separation of components
is reviewable as a diff. Run either branch locally; `main` needs no Docker.

The teaching team recommends following the steps in order, so the remote history
keeps the same shape: baseline on `main` first, containerization through a Pull
Request second.
