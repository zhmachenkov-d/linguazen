import unittest

from _load import load

select = load("select")


class TestSelect(unittest.TestCase):
    def test_no_ticket(self):
        out = select.select_ticket({"ready_to_refine": [], "ready_to_start": []})
        self.assertEqual(out["status"], "no_ticket")
        self.assertEqual(out["next_action"], "stop")

    def test_refine_before_start_without_status(self):
        out = select.select_ticket(
            {
                "ready_to_refine": [{"ref": "1.1", "status": "", "state": "backlog"}],
                "ready_to_start": [{"ref": "1.2", "status": "", "state": "backlog"}],
            }
        )
        self.assertEqual(out["status"], "selected")
        self.assertEqual(out["ticket_ref"], "1.1")
        self.assertEqual(out["next_action"], "refine")

    def test_build_order_from_status(self):
        next_doc = {
            "ready_to_refine": [{"ref": "2.1", "risk": "low"}],
            "ready_to_start": [{"ref": "1.1", "risk": "high"}],
        }
        status = {"tickets": [{"ref": "1.1"}, {"ref": "2.1"}]}
        out = select.select_ticket(next_doc, status)
        self.assertEqual(out["ticket_ref"], "1.1")
        self.assertEqual(out["next_action"], "build")

    def test_excludes_backlog(self):
        out = select.select_ticket(
            {
                "ready_to_start": [{"ref": "1.1"}],
                "backlog": {"ready_to_start": [{"ref": "old.md"}]},
            }
        )
        self.assertEqual(out["excluded_backlog"], ["old.md"])
        self.assertEqual(out["ticket_ref"], "1.1")

    def test_problems_block(self):
        out = select.select_ticket(
            {"ready_to_start": [{"ref": "1"}], "problems": ["bad toml"]}
        )
        self.assertEqual(out["status"], "blocked")
        self.assertEqual(out["questions"], ["bad toml"])


if __name__ == "__main__":
    unittest.main()
