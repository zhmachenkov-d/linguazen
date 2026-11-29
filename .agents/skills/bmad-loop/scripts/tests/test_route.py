import unittest

from _load import load

route = load("route")


class TestRoute(unittest.TestCase):
    def test_select(self):
        self.assertEqual(
            route.route_select({"status": "selected", "next_action": "build"})[
                "next_action"
            ],
            "build",
        )
        self.assertTrue(route.route_select({"status": "no_ticket"})["halt"])

    def test_build_verify_review(self):
        self.assertEqual(
            route.route_build({"status": "built"})["next_action"], "verify"
        )
        self.assertEqual(
            route.route_verify({"status": "pass"})["next_action"], "review"
        )
        self.assertEqual(
            route.route_review({"status": "approved"})["next_action"], "mark_done"
        )
        skipped = route.route_review({}, wants_thorough=False)
        self.assertEqual(skipped["synthesized"]["status"], "skipped")

    def test_mark_done_gate(self):
        left = route.route_mark_done(
            None,
            mark_done_mode="never",
            verify_status="pass",
            review_status="skipped",
        )
        self.assertFalse(left["mark"])
        self.assertEqual(left["result_status"], "left_built")
        auto = route.route_mark_done(
            None,
            mark_done_mode="auto",
            verify_status="pass",
            review_status="approved",
        )
        self.assertTrue(auto["mark"])
        blocked = route.route_mark_done(
            None,
            mark_done_mode="auto",
            verify_status="fail",
            review_status="approved",
        )
        self.assertTrue(blocked["halt"])


if __name__ == "__main__":
    unittest.main()
