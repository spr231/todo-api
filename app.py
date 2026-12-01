import logging
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, abort, g, jsonify, request

def create_app(db_path=None):
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(message)s",
    )
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.config["DB_PATH"] = db_path or os.environ.get("DB_PATH","todo.db")
    
    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
        return g.db
    
    @app.teardown_appcontext
    def close_db(exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()
            
    with app.app_context():
        db = get_db()
        db.execute("""
                   CREATE TABLE IF NOT EXISTS todos(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       title TEXT NOT NULL,
                       done INTEGER NOT NULL DEFAULT 0,
                       created_at TEXT NOT NULL
                   )
                """)
        db.commit()
        
    def to_dict(row):
        return {**dict(row), "done": bool(row["done"])}
    
    def find(todo_id):
        row = get_db().execute(
            "SELECT * FROM todos WHERE id = ?",(todo_id,)
        ).fetchone()
        if row is None:
            abort(404, "todo not found")
        return row
    
    def read_body():
        date = request.get_json(silent=True)
        if not isinstance(date, dict):
            abort(400, "JSON object required")
        return date
    
    def check_title(title):# pythonは空文字 ”” はFalse扱いだからnot none はTrue
        if not isinstance(title, str) or not title.strip():
            abort(400, "title is required")
        return title.strip()
    
    @app.errorhandler(400)
    @app.errorhandler(404)
    def handle_error(e):
        return jsonify(error=e.description), e.code
    
    @app.after_request
    def log_request(response):
        app.logger.info("%s %s %s", request.method,
                        request.path, response.status_code)
        return response
    
    @app.get("/health")
    def health():
        return jsonify(status="ok")
    
    @app.get("/todos")
    def list_todos():
        done =request.args.get("done")
        if done is None:
            rows = get_db().execute("SELECT * FROM todos ORDER BY id")
        elif done in ("true", "false"):
            rows = get_db().execute(
                "SELECT *FROM todos WHERE done = ? ORDER BY id",
                (done == "true",),
            )
        else:
            abort(400, "done must be true or false")
        return jsonify([to_dict(r) for r in rows])
    
    @app.get("/todos/<int:todo_id>")
    def get_todo(todo_id):
        return jsonify(to_dict(find(todo_id)))
    
    @app.post("/todos")
    def create_todo():
        title = check_title(read_body().get("title"))
        db = get_db()
        cur = db.execute(
            "INSERT INTO todos (title, created_at)VALUES (?, ?)",
            (title, datetime.now(timezone.utc).isoformat()),
        )
        db.commit()
        return jsonify(to_dict(find(cur.lastrowid))), 201
    
    @app.put("/todos/<int:todo_id>")
    def update_todo(todo_id):
        row = find(todo_id)
        data = read_body()
        title = check_title(data.get("title",row["title"]))
        done = data.get("done", bool(row["done"]))
        if not isinstance(done, bool):
            abort(400, "done must be boolean")
        db = get_db()
        db.execute(
            "UPDATE todos SET title = ?, done = ? WHERE id = ?",
            (title, done, todo_id),
        )
        db.commit()
        return jsonify(to_dict(find(todo_id)))
    
    @app.delete("/todos/<int:todo_id>")
    def delete_todo(todo_id):
        find(todo_id)
        db =get_db()
        db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        db.commit()
        return "", 204
    
    
    return app