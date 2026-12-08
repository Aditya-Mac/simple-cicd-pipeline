
"""Task Management API with SQLite persistence."""

import sqlite3

from flask import Flask, jsonify, request, g

app = Flask(__name__)

app.config["DATABASE"] = "/data/tasks.db"

VALID_STATUSES = ["pending", "in-progress", "completed"]


def get_db():
    """Return a database connection for the current request."""
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row

    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    """Close the database connection after each request."""
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    """Create the tasks table if it does not exist."""
    connection = sqlite3.connect(app.config["DATABASE"])

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending'
            )
        """)
        connection.commit()
    finally:
        connection.close()


@app.route("/")
def home():
    """Return the application welcome message."""
    return jsonify(
        message="Welcome to Task Management API",
        version="1.0"
    )


@app.route("/health")
def health():
    """Return the application health status."""
    return jsonify(status="healthy")


@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    """Return all tasks."""
    db = get_db()
    rows = db.execute(
        "SELECT * FROM tasks ORDER BY id"
    ).fetchall()

    return jsonify([dict(row) for row in rows]), 200


@app.route("/api/tasks", methods=["POST"])
def create_task():
    """Create a new task."""
    data = request.get_json(silent=True) or {}
    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify(error="Task title is required"), 400

    db = get_db()

    cursor = db.execute(
        "INSERT INTO tasks (title) VALUES (?)",
        (title.strip(),)
    )
    db.commit()

    task = db.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (cursor.lastrowid,)
    ).fetchone()

    return jsonify(dict(task)), 201


@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """Update an existing task."""
    db = get_db()

    task = db.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    if task is None:
        return jsonify(error="Task not found"), 404

    data = request.get_json(silent=True) or {}

    title = data.get("title", task["title"])
    status = data.get("status", task["status"])

    if not isinstance(title, str) or not title.strip():
        return jsonify(error="Task title cannot be empty"), 400

    if not isinstance(status, str) or status not in VALID_STATUSES:
        return jsonify(error="Invalid task status"), 400

    db.execute(
        "UPDATE tasks SET title = ?, status = ? WHERE id = ?",
        (title.strip(), status, task_id)
    )
    db.commit()

    updated_task = db.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,)
    ).fetchone()

    return jsonify(dict(updated_task)), 200


@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """Delete an existing task."""
    db = get_db()

    cursor = db.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,)
    )
    db.commit()

    if cursor.rowcount == 0:
        return jsonify(error="Task not found"), 404

    return jsonify(message="Task deleted successfully"), 200


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
