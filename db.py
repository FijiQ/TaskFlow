import sqlite3
from datetime import datetime, date
from pathlib import Path
from typing import Optional
from models import Task, Subtask, Priority, Recurrence


DB_PATH = Path.home() / ".taskflow" / "tasks.db"


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                description TEXT DEFAULT '',
                priority    INTEGER DEFAULT 2,
                deadline    TEXT,
                recurrence  TEXT DEFAULT 'none',
                completed   INTEGER DEFAULT 0,
                created_at  TEXT NOT NULL,
                tags        TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS subtasks (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id   INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
                title     TEXT NOT NULL,
                completed INTEGER DEFAULT 0
            );
        """)


# ── helpers ──────────────────────────────────────────────────────────────────

def _row_to_task(row: sqlite3.Row, subtasks: list[Subtask]) -> Task:
    return Task(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        priority=Priority(row["priority"]),
        deadline=date.fromisoformat(row["deadline"]) if row["deadline"] else None,
        recurrence=row["recurrence"],
        completed=bool(row["completed"]),
        created_at=datetime.fromisoformat(row["created_at"]),
        tags=[t for t in row["tags"].split(",") if t],
        subtasks=subtasks,
    )


def _fetch_subtasks(conn: sqlite3.Connection, task_id: int) -> list[Subtask]:
    rows = conn.execute(
        "SELECT * FROM subtasks WHERE task_id = ? ORDER BY id", (task_id,)
    ).fetchall()
    return [Subtask(id=r["id"], task_id=r["task_id"], title=r["title"],
                    completed=bool(r["completed"])) for r in rows]


# ── CRUD ─────────────────────────────────────────────────────────────────────

def get_all_tasks() -> list[Task]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks ORDER BY completed ASC, priority DESC, deadline ASC NULLS LAST"
        ).fetchall()
        tasks = []
        for row in rows:
            subtasks = _fetch_subtasks(conn, row["id"])
            tasks.append(_row_to_task(row, subtasks))
        return tasks


def get_task(task_id: int) -> Optional[Task]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        if not row:
            return None
        subtasks = _fetch_subtasks(conn, task_id)
        return _row_to_task(row, subtasks)


def create_task(task: Task) -> Task:
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO tasks (title, description, priority, deadline, recurrence,
                                  completed, created_at, tags)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                task.title,
                task.description,
                int(task.priority),
                task.deadline.isoformat() if task.deadline else None,
                task.recurrence,
                int(task.completed),
                task.created_at.isoformat(),
                ",".join(task.tags),
            ),
        )
        task_id = cursor.lastrowid
        for sub in task.subtasks:
            conn.execute(
                "INSERT INTO subtasks (task_id, title, completed) VALUES (?, ?, ?)",
                (task_id, sub.title, int(sub.completed)),
            )
        conn.commit()
    return get_task(task_id)


def update_task(task: Task) -> Task:
    with get_connection() as conn:
        conn.execute(
            """UPDATE tasks SET title=?, description=?, priority=?, deadline=?,
               recurrence=?, completed=?, tags=? WHERE id=?""",
            (
                task.title,
                task.description,
                int(task.priority),
                task.deadline.isoformat() if task.deadline else None,
                task.recurrence,
                int(task.completed),
                ",".join(task.tags),
                task.id,
            ),
        )
        # Sync subtasks: delete old, insert new
        conn.execute("DELETE FROM subtasks WHERE task_id = ?", (task.id,))
        for sub in task.subtasks:
            conn.execute(
                "INSERT INTO subtasks (task_id, title, completed) VALUES (?, ?, ?)",
                (task.id, sub.title, int(sub.completed)),
            )
        conn.commit()
    return get_task(task.id)


def delete_task(task_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()


def toggle_task(task_id: int) -> Task:
    with get_connection() as conn:
        conn.execute(
            "UPDATE tasks SET completed = NOT completed WHERE id = ?", (task_id,)
        )
        conn.commit()
    return get_task(task_id)


def toggle_subtask(subtask_id: int):
    with get_connection() as conn:
        conn.execute(
            "UPDATE subtasks SET completed = NOT completed WHERE id = ?", (subtask_id,)
        )
        conn.commit()


# ── Statistics ────────────────────────────────────────────────────────────────

def get_stats() -> dict:
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        completed = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 1"
        ).fetchone()[0]
        overdue = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 0 AND deadline < ?",
            (date.today().isoformat(),),
        ).fetchone()[0]
        by_priority = {}
        for p in Priority:
            count = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE priority = ? AND completed = 0",
                (int(p),),
            ).fetchone()[0]
            by_priority[p.label()] = count

        # Completed last 7 days
        from datetime import timedelta
        week_ago = (datetime.now() - timedelta(days=7)).isoformat()
        week_done = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 1 AND created_at >= ?",
            (week_ago,),
        ).fetchone()[0]

        return {
            "total": total,
            "completed": completed,
            "active": total - completed,
            "overdue": overdue,
            "completion_rate": round(completed / total * 100) if total else 0,
            "by_priority": by_priority,
            "week_done": week_done,
        }


# ── Recurrence ────────────────────────────────────────────────────────────────

def spawn_recurring_tasks():
    """Create new instances of recurring tasks that are completed."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE recurrence != 'none' AND completed = 1"
        ).fetchall()
        for row in rows:
            rec = row["recurrence"]
            today = date.today()
            new_deadline = None
            if row["deadline"]:
                dl = date.fromisoformat(row["deadline"])
                from datetime import timedelta
                if rec == "daily":
                    new_deadline = dl + timedelta(days=1)
                elif rec == "weekly":
                    new_deadline = dl + timedelta(weeks=1)
                elif rec == "monthly":
                    # Approximate month
                    new_deadline = dl.replace(month=dl.month % 12 + 1)

            # Only spawn if not already spawned (no active task with same title+recurrence)
            exists = conn.execute(
                "SELECT 1 FROM tasks WHERE title=? AND recurrence=? AND completed=0",
                (row["title"], rec),
            ).fetchone()
            if not exists:
                conn.execute(
                    """INSERT INTO tasks (title, description, priority, deadline,
                                          recurrence, completed, created_at, tags)
                       VALUES (?, ?, ?, ?, ?, 0, ?, ?)""",
                    (
                        row["title"],
                        row["description"],
                        row["priority"],
                        new_deadline.isoformat() if new_deadline else None,
                        rec,
                        datetime.now().isoformat(),
                        row["tags"],
                    ),
                )
        conn.commit()
