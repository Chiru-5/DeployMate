
from flask import (
    jsonify,
    request,
    render_template
)

from .models import db, Task


def register_routes(app):

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return jsonify({
            "status": "UP",
            "service": "DeployMate"
        })

    # GET: Retrieve all tasks
    @app.route("/api/tasks", methods=["GET"])
    def get_tasks():

        tasks = Task.query.order_by(
            Task.id.desc()
        ).all()

        return jsonify([
            task.to_dict()
            for task in tasks
        ])

    # POST: Create a new task
    @app.route("/api/tasks", methods=["POST"])
    def create_task():

        data = request.get_json()

        if not data or not isinstance(data.get("title"), str):
            return jsonify({
                "error": "Title is required"
            }), 400

        title = data["title"].strip()

        if not title:
            return jsonify({
                "error": "Title is required"
            }), 400

        task = Task(title=title)

        db.session.add(task)
        db.session.commit()

        return jsonify(task.to_dict()), 201

    # PUT: Update task completion status
    @app.route("/api/tasks/<int:task_id>", methods=["PUT"])
    def update_task(task_id):

        task = db.session.get(Task, task_id)

        if task is None:
            return jsonify({
                "error": "Task not found"
            }), 404

        data = request.get_json(silent=True) or {}
        task.completed = bool(data.get("completed", False))

        db.session.commit()

        return jsonify({
            "message": "Task updated"
        })

    # DELETE: Delete a task
    @app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
    def delete_task(task_id):

        task = db.session.get(Task, task_id)

        if task is None:
            return jsonify({
                "error": "Task not found"
            }), 404

        db.session.delete(task)
        db.session.commit()

        return jsonify({
            "message": "Task deleted"
        })
