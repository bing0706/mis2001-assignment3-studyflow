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
