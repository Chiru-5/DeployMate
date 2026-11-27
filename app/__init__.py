from flask import Flask
from pathlib import Path


def create_app():
    app = Flask(__name__)

    app.config["DATABASE"] = (
        Path(app.instance_path) / "tasks.db"
    )

    Path(app.instance_path).mkdir(
        parents=True,
        exist_ok=True
    )

    from .routes import register_routes
    register_routes(app)

    return app