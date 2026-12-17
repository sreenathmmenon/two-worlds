"""Offline regression and abstention tests for new repair paths."""

import json, sys, unittest
from pathlib import Path

folder = Path(__file__).resolve().parent
sys.path[:0] = [str(folder), str(folder.parent)]
from precision_reader import chronological, bounded, ordered_change
from precision_review import proposal
from precision_final import review, dated
from precision_inputs import make
from precision_energy import create
from verify import read
from proof import parse


def program(**kw):
    d = dict(
        kind="points", before=15, after=18, early_n=None, late_n=None, op="=", value=3
    )
    return json.dumps({**d, **kw}, separators=(",", ":"))


E = "Enrollment was 15% in 2015 and 18% in 2021."
C = "The rate increased by at least 3 percentage points."
B = program()[:-1] + ',"kind":"points"}'


class Safety(unittest.TestCase):
    def test_generator(self):
        for sub, fun in [("fresh", make), ("energy", create)]:
            self.assertEqual(fun(), read(folder / f"precision/{sub}/gold.jsonl"))

    def test_prefix(self):
        with self.assertRaises(ValueError):
            parse(B)
        r = review(B, E, C, lambda _: self.fail("unnecessary retry"))
        self.assertEqual(r["bounded"], program())
        self.assertEqual(r["raw"], B)
        self.assertEqual(r["facts"]["op"], ">=")
        self.assertEqual(r["decision"]["verdict"], "SUPPORTED")
        self.assertTrue(r["review"] and r["changes"])

    def test_reject_malformed(self):
        for raw in (
            "{",
            "{}",
            program()[:-1],
            B.replace("15", "true"),
            B.replace("15", '15,"before":15'),
            B.replace("3,", "4,"),
            B.replace("3,", '3,"note":null,'),
            B.replace("18", "19"),
        ):
            with self.subTest(raw=raw):
                self.assertIsNone(bounded(raw, E, C))

    def test_compound(self):
        for c in [
            C.replace("increased", "did not increase"),
            C + " If confirmed.",
            C.replace("at least", "roughly"),
            C.replace("percentage points", "percent"),
            C.replace("3", "4"),
            C.replace("increased", "decreased"),
        ]:
            self.assertIsNone(bounded(B, E, c))

    def test_count(self):
        raw = program(kind="count", op=">", value=2, late_n=2021)
        label = "The number of students increased."
        r = review(raw, E, label)
        self.assertEqual(r["decision"]["verdict"], "INSUFFICIENT")
        self.assertEqual(len(r["decision"]["worlds"]), 2)
        for s in [
            " The sample was fixed.",
            " The totals were 100 and 200.",
            " Both groups had equal size.",
            " It was 5% earlier.",
        ]:
            self.assertIsNone(proposal(raw, E + s, label))
        for c in [
            "The number of students increased by 3.",
            "More than two students joined.",
            "The number of students did not increase.",
            "The rate increased.",
        ]:
            self.assertIsNone(proposal(raw, E, c))

    def test_signed(self):
        r = review(program(value=-3), E, C)
        self.assertEqual(r["facts"]["value"], 3)
        self.assertEqual(r["facts"]["op"], ">=")
        self.assertIsNone(proposal(program(value=-2), E, C))
        self.assertIsNone(proposal(program(value=-3), E.replace("2015", "2024"), C))

    def test_descending(self):
        e = "The share was 18% in 2021, compared with 15% in 2015."
        r = review(program(before=18, after=15), e, C)
        self.assertEqual(r["decision"]["verdict"], "SUPPORTED")
        self.assertTrue(r["changes"])
        self.assertIsNone(ordered_change(program(before=17), e, C))
        self.assertIsNone(chronological(e.replace("2015", "2021")))
        self.assertIsNone(chronological(e.replace("was", "was roughly")))

    def test_tables(self):
        e = "| Period | Solar (%) |\n|---|---|\n| 2015 | 15 |\n| 2021 | 18 |"
        self.assertEqual(review(program(), e, C)["facts"]["op"], ">=")
        for v in [
            e.replace("(%)", ""),
            e.replace("2015", "2021"),
            e + "\n| 2022 | 24 |",
            e.replace("2021", "Q2"),
            e.replace("2015", "2020–21"),
        ]:
            self.assertIsNone(chronological(v))

    def test_retry_bound(self):
        calls = []
        r = review("{", E, C, lambda q: calls.append(q) or "{")
        self.assertEqual(len(calls), 1)
        self.assertIn("hold", r)
        self.assertEqual(r["first_attempt"], "{")

    def test_year_comparison(self):
        e = "Of all riders, 10% rode on Monday in 2017, compared with 12% in 2020."
        c = "Monday riders were more numerous in 2020 than in 2017."
        for a, b, v in [(12, 10, None), (10, 12, 2)]:
            raw = program(kind="count", before=a, after=b, value=v, op=">")
            r = dated(raw, e, c)
            self.assertEqual(r["facts"]["before"], 10)
            self.assertEqual(len(r["decision"]["worlds"]), 2)
            self.assertIsNone(dated(raw, e, c.replace("2017", "2018")))
            self.assertIsNone(dated(raw, e.replace("all riders", "the same riders"), c))
            self.assertIsNone(dated(raw, e.replace("all riders", "250 riders"), c))
            self.assertIsNone(dated(raw, e, c.replace("more", "less")))
            self.assertIsNone(dated(raw, e, c.replace("were", "were not")))
            self.assertIsNone(dated(raw, e.replace("10%", "11%"), c))

    def test_limit(self):
        with self.assertRaises(ValueError):
            review(B, "x" * 2001, C)


if __name__ == "__main__":
    unittest.main()
