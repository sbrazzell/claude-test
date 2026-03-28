from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_FILE = os.path.join(os.path.dirname(__file__), "tasks.db")


def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                title    TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'medium',
                done     INTEGER NOT NULL DEFAULT 0,
                created  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            )
        """)


@app.route("/")
def index():
    filter_by = request.args.get("filter", "active")
    with get_db() as conn:
        if filter_by == "done":
            tasks = conn.execute(
                "SELECT * FROM tasks WHERE done=1 ORDER BY created DESC"
            ).fetchall()
        elif filter_by == "all":
            tasks = conn.execute(
                "SELECT * FROM tasks ORDER BY done ASC, created DESC"
            ).fetchall()
        else:
            tasks = conn.execute(
                "SELECT * FROM tasks WHERE done=0 ORDER BY "
                "CASE priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END, created ASC"
            ).fetchall()
        counts = conn.execute(
            "SELECT SUM(done=0) as active, SUM(done=1) as done, COUNT(*) as total FROM tasks"
        ).fetchone()
    return render_template("index.html", tasks=tasks, counts=counts, filter=filter_by)


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("task", "").strip()
    priority = request.form.get("priority", "medium")
    if title and priority in ("high", "medium", "low"):
        with get_db() as conn:
            conn.execute(
                "INSERT INTO tasks (title, priority) VALUES (?, ?)", (title, priority)
            )
    return redirect(url_for("index"))


@app.route("/done/<int:task_id>")
def mark_done(task_id):
    with get_db() as conn:
        conn.execute("UPDATE tasks SET done=1 WHERE id=?", (task_id,))
    return redirect(request.referrer or url_for("index"))


@app.route("/delete/<int:task_id>")
def delete(task_id):
    with get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=8080)
