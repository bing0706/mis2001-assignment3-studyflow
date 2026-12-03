import os
from datetime import date

from flask import Flask, jsonify, request
from sqlalchemy import Boolean, Integer, String, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from werkzeug.exceptions import HTTPException


class Base(DeclarativeBase):
    pass


class Task(Base):
    __tablename__ = "tasks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(120))
    course: Mapped[str] = mapped_column(String(40), default="General")
    due: Mapped[str] = mapped_column(String(10), default="")
    done: Mapped[bool] = mapped_column(Boolean, default=False)

    def as_dict(self):
        return {k: getattr(self, k) for k in ("id", "title", "course", "due", "done")}


def create_app(database_url=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 16384
    url = database_url or os.getenv("DATABASE_URL", "sqlite:///studyflow.db")
    engine = create_engine(url, pool_pre_ping=True)
    app.extensions['db_engine'] = engine
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine)

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    @app.get("/api/health")
    def health():
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return jsonify(status="ok", database="connected")
        except Exception:
            app.logger.exception("Database health check failed")
            return jsonify(status="unavailable"), 503

    def validated(data, partial=False):
        if not isinstance(data, dict):
            raise ValueError("Send a JSON object.")
        if set(data) - {"title", "course", "due", "done"}:
            raise ValueError("Unknown task field.")
        out = {}
        for field, limit in (("title", 120), ("course", 40), ("due", 10)):
            if field in data:
                if not isinstance(data[field], str):
                    raise ValueError(f"{field} must be text.")
                value = data[field].strip()
                if len(value) > limit or (field in ("title", "course") and not value):
                    raise ValueError(f"{field} must contain 1-{limit} characters.")
                if field == "due" and value:
                    if date.fromisoformat(value).isoformat() != value:
                        raise ValueError("Use YYYY-MM-DD for due dates.")
                out[field] = value
        if not partial and "title" not in out:
            raise ValueError("title is required.")
        if "done" in data:
            if type(data["done"]) is not bool:
                raise ValueError("done must be true or false.")
            out["done"] = data["done"]
        return out

    @app.get("/api/tasks")
    def list_tasks():
        with sessions() as session:
            return jsonify([t.as_dict() for t in session.scalars(select(Task).order_by(Task.id.desc()))])

    @app.post("/api/tasks")
    def add_task():
        try:
            values = validated(request.get_json())
        except (ValueError, TypeError) as error:
            return jsonify(error=str(error)), 400
        with sessions.begin() as session:
            task = Task(**values)
            session.add(task)
            session.flush()
            result = task.as_dict()
        return jsonify(result), 201

    @app.route("/api/tasks/<int:task_id>", methods=["PATCH", "DELETE"])
    def modify_task(task_id):
        values = {}
        if request.method == "PATCH":
            try:
                values = validated(request.get_json(), partial=True)
            except (ValueError, TypeError) as error:
                return jsonify(error=str(error)), 400
        with sessions.begin() as session:
            task = session.get(Task, task_id)
            if task is None:
                return jsonify(error="Task not found."), 404
            if request.method == "DELETE":
                session.delete(task)
                return "", 204
            for key, value in values.items():
                setattr(task, key, value)
            session.flush()
            result = task.as_dict()
        return jsonify(result)

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000)
