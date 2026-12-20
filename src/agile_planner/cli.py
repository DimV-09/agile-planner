"""Интерфейс командной строки."""
import argparse
import sys
from . import db, core

COLS = (("backlog", "БЭКЛОГ"), ("todo", "К ДЕЛАНИЮ"),
        ("doing", "В РАБОТЕ"), ("done", "ГОТОВО"))


def show_tasks(rows):
    if not rows:
        print("Задач нет.")
        return
    print("%-4s %-38s %-4s %-8s %-10s %s" %
          ("ID", "НАЗВАНИЕ", "SP", "ПРИОР", "СТАТУС", "СПРИНТ"))
    for r in rows:
        print("%-4s %-38s %-4s %-8s %-10s %s" %
              (r["id"], r["title"][:38], r["points"], r["priority"],
               r["status"], r["sprint_id"] or "-"))


def build_parser():
    p = argparse.ArgumentParser(prog="agile-planner",
                                description="Личный планировщик Agile")
    p.add_argument("--db", default="planner.db")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    a = sub.add_parser("add")
    a.add_argument("title")
    a.add_argument("--points", type=int, default=3)
    a.add_argument("--priority", default="medium")
    a.add_argument("--sprint", type=int)
    l = sub.add_parser("list")
    l.add_argument("--status")
    l.add_argument("--sprint", type=int)
    m = sub.add_parser("move")
    m.add_argument("id", type=int)
    m.add_argument("status")
    s = sub.add_parser("sprint")
    s.add_argument("name")
    s.add_argument("--goal", default="")
    s.add_argument("--start", required=True)
    s.add_argument("--end", required=True)
    b = sub.add_parser("board")
    b.add_argument("--sprint", type=int)
    t = sub.add_parser("stats")
    t.add_argument("sprint", type=int)
    e = sub.add_parser("export")
    e.add_argument("--out", default="export.json")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    conn = db.connect(args.db)
    db.init(conn)
    try:
        if args.cmd == "init":
            print("База данных готова:", args.db)
        elif args.cmd == "add":
            print("Задача создана, ID =",
                  core.add_task(conn, args.title, args.points,
                                args.priority, args.sprint))
        elif args.cmd == "list":
            show_tasks(core.tasks(conn, args.status, args.sprint))
        elif args.cmd == "move":
            core.move(conn, args.id, args.status)
            print("Задача %s переведена в %s" % (args.id, args.status))
        elif args.cmd == "sprint":
            print("Спринт создан, ID =",
                  core.add_sprint(conn, args.name, args.goal,
                                  args.start, args.end))
        elif args.cmd == "board":
            data = core.board(conn, args.sprint)
            for key, title in COLS:
                print("\n== %s ==" % title)
                show_tasks(data[key])
        elif args.cmd == "stats":
            s = core.stats(conn, args.sprint)
            print("Всего SP: %s, выполнено SP: %s (%s%%)" %
                  (s["total"], s["done"], s["percent"]))
            print("Velocity спринта:", core.velocity(conn, args.sprint))
            for r in s["rows"]:
                print("  %-10s задач: %-3s SP: %s" %
                      (r["status"], r["n"], r["sp"]))
        elif args.cmd == "export":
            with open(args.out, "w", encoding="utf-8") as f:
                f.write(core.export_json(conn))
            print("Выгружено в", args.out)
    except core.PlannerError as exc:
        print("Ошибка:", exc, file=sys.stderr)
        return 1
    return 0
