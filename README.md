# Task Manager

A responsive task-management dashboard built with vanilla HTML, CSS, and JavaScript, backed by a Flask REST API and persistent SQLite storage.

## Architecture

```text
frontend/       Static dashboard (HTML, CSS, vanilla JavaScript)
backend/        Flask API, SQLite connection/schema, and Task persistence model
tests/          pytest API integration tests
requirements.txt
```

The frontend calls the API at `http://127.0.0.1:5000/api/tasks`. SQLite data is stored in `backend/tasks.db` by default. Set `TASK_MANAGER_DB` to use another database file.

## Requirements

- Python 3.9 or later
- pip
- A modern web browser

## Install

Run these commands from the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell prevents environment activation, either allow activation for your user or use the venv interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the application

1. Start the backend from the project root:

   ```powershell
   python -m backend.app
   ```

   The API listens on `http://127.0.0.1:5000`. The database and table are initialized automatically.

2. In a separate terminal, serve the frontend from the project root:

   ```powershell
   python -m http.server 8000 --directory frontend
   ```

3. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser. Keep both terminals running. The API permits cross-origin requests from the documented local frontend addresses.

## API

All request and response bodies use JSON except successful deletion (`204 No Content`).

| Method | Endpoint | Purpose | Success |
| --- | --- | --- | --- |
| `GET` | `/api/tasks` | List tasks, newest first | `200`, `{"tasks": [...]}` |
| `POST` | `/api/tasks` | Create a task | `201`, `{"task": {...}}` |
| `PUT` | `/api/tasks/<id>` | Update one or more task fields | `200`, `{"task": {...}}` |
| `DELETE` | `/api/tasks/<id>` | Delete a task | `204` |

Task fields: `id`, `title`, `description`, `status`, and `created_at`. Creation requires a non-blank `title` (up to 200 characters); `description` is optional (up to 2,000 characters). Valid statuses are `pending`, `in_progress`, and `completed`. PUT accepts any non-empty subset of `title`, `description`, and `status`.

Invalid input returns `400` with `{"error": "..."}`. A missing task returns `404` with an error body. Unexpected server errors return `500` with a generic error body and are logged by the backend.

Example:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/tasks `
  -ContentType "application/json" -Body '{"title":"Plan the week","description":"Choose top priorities"}'
```

## Tests

Install the requirements, then run from the project root:

```powershell
python -m pytest
```

Tests use a temporary SQLite database and do not modify the application database.
