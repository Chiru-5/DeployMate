import sqlite3

from flask import (
    jsonify,
    request,
    render_template,
    current_app
)

from .models import get_db, init_db


def register_routes(app):

    init_db(app.config["DATABASE"])

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return jsonify({
            "status": "UP",
            "service": "DeployMate"
        })

    @app.route("/api/tasks", methods=["GET"])
    def get_tasks():

        db = get_db(app.config["DATABASE"])

        tasks = db.execute("""
            SELECT id, title, completed
            FROM tasks
            ORDER BY id DESC
        """).fetchall()

        db.close()

        return jsonify([
            {
                "id": task["id"],
                "title": task["title"],
                "completed": bool(task["completed"])
            }
            for task in tasks
        ])

    @app.route("/api/tasks", methods=["POST"])
    def create_task():

        data = request.get_json()

        if not data or not data.get("title"):
            return jsonify({
                "error": "Title is required"
            }), 400

        title = data["title"].strip()

        db = get_db(app.config["DATABASE"])

        cursor = db.execute(
            """
            INSERT INTO tasks (title)
            VALUES (?)
            """,
            (title,)
        )

        db.commit()

        task_id = cursor.lastrowid

        db.close()

        return jsonify({
            "id": task_id,
            "title": title,
            "completed": False
        }), 201

    @app.route("/api/tasks/<int:task_id>", methods=["PUT"])
    def update_task(task_id):

        data = request.get_json()

        completed = bool(
            data.get("completed", False)
        )

        db = get_db(app.config["DATABASE"])

        result = db.execute(
            """
            UPDATE tasks
            SET completed = ?
            WHERE id = ?
            """,
            (int(completed), task_id)
        )

        db.commit()

        if result.rowcount == 0:
            db.close()

            return jsonify({
                "error": "Task not found"
            }), 404

        db.close()

        return jsonify({
            "message": "Task updated"
        })

    @app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
    def delete_task(task_id):

        db = get_db(app.config["DATABASE"])

        result = db.execute(
            """
            DELETE FROM tasks
            WHERE id = ?
            """,
            (task_id,)
        )

        db.commit()

        if result.rowcount == 0:
            db.close()

            return jsonify({
                "error": "Task not found"
            }), 404

        db.close()

        return jsonify({
            "message": "Task deleted"
        })