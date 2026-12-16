from direction import resolve
import unittest


class Direction(unittest.TestCase):
    def test_falling(self):
        for comparison, result in [
            ("at most", ">="),
            ("at least", "<="),
            ("more than", "<"),
            ("under", ">"),
            ("exactly", "="),
        ]:
            d = dict(kind="points", op="=", value=-5)
            revised, _ = resolve(
                d, "The rate decreased by " + comparison + " 5 percentage points."
            )
            self.assertEqual(revised["op"], result)
            self.assertEqual(d["op"], "=")

    def test_rising(self):
        d = dict(kind="relative", op="<", value=5)
        revised, _ = resolve(d, "The rate climbed by over 5%.")
        self.assertEqual(revised["op"], ">")

    def test_skip(self):
        d = dict(kind="relative", op=">", value=-5)
        for text in [
            "The share fell by more than 5 percentage points.",
            "The share fell by more than 6%.",
            "It did not fall by over 5%.",
            "If it fell by more than 5%, what then?",
            "It fell by more than 5% and rose by 6%.",
            "It never fell by more than 5%.",
            "The rate rose by over 5%.",
        ]:
            self.assertEqual(resolve(d, text), (d, None))


if __name__ == "__main__":
    unittest.main()
