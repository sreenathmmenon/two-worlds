"""Check rounding extremes, cohort linkage, arithmetic integrity and tamper detection."""

import sys, unittest, json
from pathlib import Path
from fractions import Fraction as F

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from bls_score import bounds, direction, source_record, prepare
from transfer_score import prepare as transfer
from retry_score import prepare as retry
from decision_report import paired
from score import grade
from verify import read


class ReviewContract(unittest.TestCase):
    def setUp(self):
        self.evidence = "Membership was 15.8% in 2021 and 16.0% in 2022."
        self.claim = "Fewer workers belonged to a union in 2022."
        self.p = dict(
            kind="count",
            before=15.8,
            after=16.0,
            early_n=2021,
            late_n=2022,
            op="<",
            value=-0.2,
        )

    def test_years(self):
        from reading import inspect

        text = json.dumps(self.p)
        r = inspect(text, self.evidence, self.claim)
        self.assertEqual(r["raw"], text)
        self.assertTrue(r["review"])
        self.assertEqual(len(r["changes"]), 3)
        self.assertEqual(r["decision"]["verdict"], "INSUFFICIENT")
        self.assertIsNone(r["facts"]["early_n"])

    def test_number_and_negation(self):
        from count_review import candidate

        for s in [
            "Membership fell by 6.",
            "Membership did not fall.",
            "Membership fell by one thousand.",
            "The rate fell.",
            "There were more workers.",
            "Fewer than 200 workers joined.",
        ]:
            self.assertIsNone(candidate(json.dumps(self.p), self.evidence, s))
        self.assertIsNone(
            candidate(json.dumps(self.p), self.evidence + " Total 3000.", self.claim)
        )

    def test_reversed(self):
        from reading import inspect

        self.assertIn(
            "hold",
            inspect(
                json.dumps(
                    dict(
                        self.p,
                        before=16,
                        after=15.8,
                        value=None,
                        early_n=None,
                        late_n=None,
                    )
                ),
                self.evidence,
                self.claim,
            ),
        )

    def test_live_review(self):
        from server import qualify
        from fallback import select_reading

        raw = json.dumps(self.p)
        result = qualify(
            select_reading("", raw, "specialist"),
            dict(evidence=self.evidence, claim=self.claim, exact=True),
        )
        self.assertTrue(result["review"])
        self.assertEqual(result["translation"], raw)
        self.assertIn("count_review", result)
        self.assertNotIn("decision", result)

    def test_signed(self):
        from reading import inspect

        d = dict(
            kind="relative",
            before=20,
            after=17,
            value=-7,
            op=">",
            early_n=None,
            late_n=None,
        )
        r = inspect(
            json.dumps(d), "Earlier 20%, now 17%.", "The rate fell by more than 7%."
        )
        self.assertEqual(r["decision"]["verdict"], "SUPPORTED")
        self.assertTrue(r["changes"])
        self.assertIn(
            "hold",
            inspect(
                json.dumps(dict(d, value=7)),
                "Earlier 20%, now 17%.",
                "The rate fell by more than 7%.",
            ),
        )


class SecondReading(unittest.TestCase):
    def test_all_recorded_retries(self):
        from reading import review_reading, retry_prompt
        from retry_score import prepare as generate

        tasks = generate()
        questions = read(here / "retry/prompts.jsonl")
        outputs = read(here / "retry/specialist.jsonl")
        answers = {
            x["id"]: y["output"] for x, y in zip(questions, outputs, strict=True)
        }
        n = 0
        for k, (refs, first) in tasks.items():
            for r, o in zip(refs, first, strict=True):
                if r["id"] not in answers:
                    continue
                self.assertEqual(
                    questions[n]["prompt"], retry_prompt(r["evidence"], r["claim"])
                )
                got = review_reading(
                    o["output"],
                    r["evidence"],
                    r["claim"],
                    lambda query: answers[r["id"]],
                )
                self.assertEqual(got["first_attempt"], o["output"])
                if k != "direction":
                    self.assertEqual(got["facts"], r["program"])
                self.assertTrue(got["review"])
                n += 1
        self.assertEqual(n, 55)

    def test_valid_is_never_replaced(self):
        from reading import review_reading

        r = prepare()[0]
        out = review_reading(
            json.dumps(r["program"]),
            r["evidence"],
            r["claim"],
            lambda query: self.fail("valid output replaced"),
        )
        self.assertNotIn("first_attempt", out)
        self.assertEqual(out["decision"], r["answer"])


class SourceTests(unittest.TestCase):
    def test_touching(self):
        self.assertEqual(direction([1, 2], [2, 3]), 0)
        self.assertEqual(direction([8, 10], [0, 7]), -1)
        self.assertEqual(direction([1, 2], [3, 4]), 1)

    def test_rounding_limits(self):
        self.assertEqual(bounds("0.0", 1), (0, F(3, 4)))
        self.assertEqual(bounds("100.0", 1)[1], 1500)
        self.assertEqual(bounds("10.1", 1000)[0], F("0.1005") * 999500)
        self.assertRaises(AssertionError, bounds, "100.5", 3)

    def test_release(self):
        record = source_record(
            "United States", 136393, 14012, "10.3", 141673, 14285, "10.1"
        )
        self.assertTrue(record["reversal"])
        self.assertEqual(record["resolved"], 1)
        self.assertEqual(record["members"][1] - record["members"][0], 273)

    def test_erroneous_member_count(self):
        self.assertRaises(
            AssertionError, source_record, "example", 100, 80, "10.0", 100, 10, "10.0"
        )

    def test_enumeration(self):
        data = prepare()
        self.assertEqual(len(data), 51)
        cases = [r["id"] for r in data if r["source"]["reversal"]]
        self.assertEqual(
            cases,
            [
                "Connecticut",
                "District of Columbia",
                "Hawaii",
                "New Jersey",
                "Oklahoma",
                "Pennsylvania",
                "Vermont",
                "Wyoming",
            ],
        )
        self.assertEqual(sum(bool(r["source"]["resolved"]) for r in data), 46)

    def test_separation(self):
        data = prepare()
        for r, p in zip(data, read(here / "bls51/prompts.jsonl"), strict=True):
            self.assertEqual(set(p), {"id", "prompt"})
            self.assertTrue(
                p["prompt"].endswith(r["evidence"] + "\nClaim: " + r["claim"])
            )
            self.assertNotIn("members21_k", p["prompt"])
            self.assertFalse(grade(r, "INSUFFICIENT", "translate")["proof"])

    def test_exactness(self):
        r = prepare()[0]
        swapped = dict(
            r["program"], before=r["program"]["after"], after=r["program"]["before"]
        )
        m = grade(r, json.dumps(swapped), "translate")
        self.assertTrue(m["correct"])
        self.assertFalse(m["exact"])

    def test_all_inputs(self):
        self.assertEqual(len(transfer()), 84)
        self.assertEqual(set(retry()), {"direction", "switch", "heldout"})

    def test_later_set(self):
        from forward_score import prepare as forward
        from decision_report import overlap
        from collections import Counter

        g = forward()
        for control in (prepare(), read(here.parent / "data/train.jsonl")):
            self.assertEqual(overlap(g, control)["numeric_rows"], 0)
        self.assertEqual(
            Counter(r["answer"]["verdict"] for r in g),
            {"SUPPORTED": 17, "CONTRADICTED": 17, "INSUFFICIENT": 17},
        )

    def test_paired_test(self):
        groups = [dict(group=str(i // 3)) for i in range(12)]
        marks = dict(
            specialist=[dict(correct=True)] * 12, three=[dict(correct=False)] * 12
        )
        self.assertEqual(paired(groups, marks)["descriptive_two_sided_sign_p"], 0.125)


if __name__ == "__main__":
    unittest.main()
