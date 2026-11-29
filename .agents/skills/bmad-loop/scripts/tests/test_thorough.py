import unittest

from _load import load

thorough = load("thorough")


class TestWantsThorough(unittest.TestCase):
    def test_always(self):
        self.assertTrue(thorough.wants_thorough("always", ""))
        self.assertTrue(thorough.wants_thorough("always", "low"))

    def test_never(self):
        self.assertFalse(thorough.wants_thorough("never", "high"))

    def test_high_risk(self):
        self.assertTrue(thorough.wants_thorough("high-risk", "high"))
        self.assertTrue(thorough.wants_thorough("high-risk", " HIGH "))
        self.assertFalse(thorough.wants_thorough("high-risk", "medium"))
        self.assertFalse(thorough.wants_thorough("high-risk", ""))


if __name__ == "__main__":
    unittest.main()
