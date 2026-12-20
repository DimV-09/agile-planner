"""Бизнес-логика планировщика Agile."""
import json
from datetime import date

STATUSES = ("backlog", "todo", "doing", "done")
PRIORITIES = ("low", "medium", "high")
POINTS = (1, 2, 3, 5, 8, 13)


class PlannerError(Exception):
    pass


def add_sprint(conn, name, goal, start, end):
    if end < start:
        raise PlannerError("Дата окончания раньше даты начала")
    cur = conn.execute(
        "INSERT INTO sprints(name, goal, start_date, end_date) VALUES(?,?,?,?)",
        (name, goal, start, end))
    conn.commit()
    return cur.lastrowid


def add_task(conn, title, points=3, priority="medium", sprint=None):
    if not title.strip():
        raise PlannerError("Пустое название задачи")
    if priority not in PRIORITIES:
        raise PlannerError("Недопустимый приоритет: " + priority)
    if points not in POINTS:
        raise PlannerError("Оценка должна быть из ряда Фибоначчи")
    cur = conn.execute(
        "INSERT INTO tasks(title, points, priority, sprint_id) VALUES(?,?,?,?)",
        (title.strip(), points, priority, sprint))
    conn.commit()
    return cur.lastrowid


def move(conn, task_id, status):
    if status not in STATUSES:
        raise PlannerError("Недопустимый статус: " + status)
    row = conn.execute("SELECT id FROM tasks WHERE id=?", (task_id,)).fetchone()
    if row is None:
        raise PlannerError("Задача не найдена: " + str(task_id))
    done = date.today().isoformat() if status == "done" else None
    conn.execute("UPDATE tasks SET status=?, done_at=? WHERE id=?",
                 (status, done, task_id))
    conn.commit()


def tasks(conn, status=None, sprint=None):
    sql = "SELECT * FROM tasks WHERE 1=1"
    args = []
    if status:
        sql += " AND status=?"
        args.append(status)
    if sprint:
        sql += " AND sprint_id=?"
        args.append(sprint)
    sql += " ORDER BY CASE priority WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, id"
    return conn.execute(sql, args).fetchall()


def board(conn, sprint=None):
    return {s: tasks(conn, status=s, sprint=sprint) for s in STATUSES}


def velocity(conn, sprint_id):
    row = conn.execute(
        "SELECT COALESCE(SUM(points),0) AS sp FROM tasks "
        "WHERE sprint_id=? AND status='done'", (sprint_id,)).fetchone()
    return row["sp"]


def stats(conn, sprint_id):
    rows = conn.execute(
        "SELECT status, COUNT(*) AS n, COALESCE(SUM(points),0) AS sp "
        "FROM tasks WHERE sprint_id=? GROUP BY status", (sprint_id,)).fetchall()
    total = sum(r["sp"] for r in rows)
    done = sum(r["sp"] for r in rows if r["status"] == "done")
    return {"rows": [dict(r) for r in rows], "total": total, "done": done,
            "percent": round(100.0 * done / total, 1) if total else 0.0}


def export_json(conn):
    return json.dumps(
        {"sprints": [dict(r) for r in conn.execute("SELECT * FROM sprints")],
         "tasks": [dict(r) for r in conn.execute("SELECT * FROM tasks")]},
        ensure_ascii=False, indent=2)
