import unittest
from agile_planner import db, core


class TestCore(unittest.TestCase):
    def setUp(self):
        self.c = db.connect(":memory:")
        db.init(self.c)

    def test_add_task(self):
        tid = core.add_task(self.c, "Настроить репозиторий", 5, "high")
        self.assertEqual(len(core.tasks(self.c)), 1)
        self.assertEqual(core.tasks(self.c)[0]["id"], tid)

    def test_invalid_points(self):
        with self.assertRaises(core.PlannerError):
            core.add_task(self.c, "Задача", 7)

    def test_move_sets_done_at(self):
        tid = core.add_task(self.c, "Задача", 3)
        core.move(self.c, tid, "done")
        self.assertIsNotNone(core.tasks(self.c)[0]["done_at"])

    def test_velocity(self):
        sid = core.add_sprint(self.c, "Спринт 1", "Цель",
                              "2026-12-01", "2026-12-14")
        a = core.add_task(self.c, "A", 5, sprint=sid)
        core.add_task(self.c, "B", 3, sprint=sid)
        core.move(self.c, a, "done")
        self.assertEqual(core.velocity(self.c, sid), 5)
        self.assertEqual(core.stats(self.c, sid)["percent"], 62.5)

    def test_board_columns(self):
        core.add_task(self.c, "A", 3)
        self.assertEqual(set(core.board(self.c)), set(core.STATUSES))


if __name__ == "__main__":
    unittest.main()
