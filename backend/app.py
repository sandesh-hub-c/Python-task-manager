"""Flask REST API for the task manager."""

import logging

from flask import Flask, current_app, jsonify, request

from .database import init_db
from .models import VALID_STATUSES, create_task, delete_task, list_tasks, update_task

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_TITLE_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 2000
UPDATABLE_FIELDS = {"title", "description", "status"}
FRONTEND_ORIGINS = {"http://127.0.0.1:8000", "http://localhost:8000"}


def validate_fields(data, partial=False):
    if not isinstance(data, dict):
        return "Request body must be a JSON object."
    unknown = set(data) - UPDATABLE_FIELDS
    if unknown:
        return f"Unknown field(s): {', '.join(sorted(unknown))}."
    if not partial and "title" not in data:
        return "Title is required."
    if partial and not data:
        return "At least one field is required."

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not title.strip():
            return "Title must be a non-empty string."
        if len(title.strip()) > MAX_TITLE_LENGTH:
            return f"Title must be at most {MAX_TITLE_LENGTH} characters."
    if "description" in data:
        description = data["description"]
        if not isinstance(description, str):
            return "Description must be a string."
        if len(description) > MAX_DESCRIPTION_LENGTH:
            return f"Description must be at most {MAX_DESCRIPTION_LENGTH} characters."
    if "status" in data:
        status = data["status"]
        if not isinstance(status, str) or status not in VALID_STATUSES:
            return f"Status must be one of: {', '.join(sorted(VALID_STATUSES))}."
    return None


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE=None)
    if test_config:
        app.config.update(test_config)
    init_db(app.config["DATABASE"])

    def database_path():
        return current_app.config["DATABASE"]

    @app.after_request
    def add_api_cors_headers(response):
        origin = request.headers.get("Origin")
        if request.path.startswith("/api/") and origin in FRONTEND_ORIGINS:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        return response

    @app.route("/api/tasks", methods=["GET", "POST", "OPTIONS"])
    def tasks_collection():
        if request.method == "OPTIONS":
            return "", 204
        if request.method == "GET":
            return jsonify(tasks=[task.to_dict() for task in list_tasks(database_path())])

        data = request.get_json(silent=True)
        error = validate_fields(data)
        if error:
            return jsonify(error=error), 400
        task = create_task(
            data["title"].strip(),
            data.get("description", "").strip(),
            data.get("status", "pending"),
            database_path(),
        )
        return jsonify(task=task.to_dict()), 201

    @app.route("/api/tasks/<int:task_id>", methods=["PUT", "DELETE", "OPTIONS"])
    def task_item(task_id):
        if request.method == "OPTIONS":
            return "", 204
        if request.method == "DELETE":
            if not delete_task(task_id, database_path()):
                return jsonify(error="Task not found."), 404
            return "", 204

        data = request.get_json(silent=True)
        error = validate_fields(data, partial=True)
        if error:
            return jsonify(error=error), 400
        changes = dict(data)
        if "title" in changes:
            changes["title"] = changes["title"].strip()
        if "description" in changes:
            changes["description"] = changes["description"].strip()
        task = update_task(task_id, changes, database_path())
        if task is None:
            return jsonify(error="Task not found."), 404
        return jsonify(task=task.to_dict())

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(error="Endpoint not found."), 404

    @app.errorhandler(500)
    def internal_error(error):
        logger.exception("Unhandled API error", exc_info=error)
        return jsonify(error="An internal server error occurred."), 500

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
