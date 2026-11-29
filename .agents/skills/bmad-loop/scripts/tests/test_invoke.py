import unittest

from _load import load

invoke = load("invoke")


class TestDispatchInvocation(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(
            invoke.dispatch_invocation("bmad-build-auto", "1.2"),
            "/bmad-build-auto ticket 1.2",
        )

    def test_thorough(self):
        self.assertEqual(
            invoke.dispatch_invocation("bmad-build-auto", "1.2", thorough=True),
            "/bmad-build-auto ticket 1.2 thorough",
        )

    def test_plan_halt(self):
        self.assertEqual(
            invoke.dispatch_invocation(
                "bmad-build-auto", "3", thorough=True, plan_halt=True
            ),
            "/bmad-build-auto ticket 3 thorough Halt after planning.",
        )


if __name__ == "__main__":
    unittest.main()
