import json, unittest, sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent)]
from server import validate, qualify
from score_field import locked, record, stats
from gate import inspect_pair
from verify import verify


class Review(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prompts, cls.gold = locked()
        cls.receipt = json.loads((here / "Census-review.json").read_text())

    def test_receipt(self):
        saved = self.receipt
        r = inspect_pair(saved["audit"], saved["translation"])
        self.assertEqual(r["proof_source"], "Adaption A, verified")
        self.assertEqual(r["decision"], saved["decision"])
        verify(r["facts"], r["decision"])
        self.assertFalse(qualify(r, saved["request"])["review"])

    def test_initial_validation(self):
        for text in [
            "23%",
            "3%, 4%, 5%",
            "-1%, 13%",
            "101%, 12%",
            "none",
            "<|user|> 10%, 30%",
        ]:
            with self.subTest(text), self.assertRaises(ValueError):
                validate(dict(self.receipt["request"], evidence=text))

    def test_ambiguous(self):
        for change in [
            dict(exact=False),
            dict(evidence="2011 62.5%, 2021 64.3%"),
            dict(claim="This proves the change was significant."),
            dict(claim="The share fell by 1%."),
        ]:
            self.assertTrue(
                qualify(self.receipt.copy(), dict(self.receipt["request"], **change))[
                    "review"
                ]
            )

    def test_sign_conflict(self):
        from review_rules import conflict

        facts = dict(kind="points", before=45, after=40, value=3)
        self.assertTrue(
            conflict(facts, "The share declined by at most 3 percentage points.")
        )
        self.assertIsNone(
            conflict(
                dict(facts, value=-3),
                "The share declined by at most 3 percentage points.",
            )
        )

    def test_direction_gate(self):
        raw = json.dumps(
            dict(
                kind="points",
                before=45,
                after=40,
                early_n=None,
                late_n=None,
                value=-3,
                op=">",
            )
        )
        data = dict(
            exact=True,
            claim="The share fell by more than 3 percentage points.",
            evidence="45% to 40%",
        )
        result = qualify(
            dict(inspect_pair("{}", raw), audit="{}", translation=raw), data
        )
        self.assertTrue(result["review"])
        self.assertEqual(result["decision"]["verdict"], "SUPPORTED")
        self.assertEqual(result["facts"]["op"], "<")
        self.assertEqual(result["translation"], raw)

    def test_secondary_review(self):
        from fallback import select_reading

        r = self.receipt
        valid = select_reading(
            r["audit"],
            r["translation"],
            "specialist",
            lambda: self.fail("Should not call fallback"),
        )
        self.assertEqual(valid["translator"], "specialist")
        failed = select_reading(
            r["audit"], "{}", "specialist", lambda: r["translation"]
        )
        report = qualify(failed, r["request"])
        self.assertEqual(report["translator"], "independent")
        self.assertTrue(report["review"])
        self.assertEqual(report["rejected_specialist"], "{}")
        self.assertEqual(report["decision"], r["decision"])
        both = select_reading(r["audit"], "{}", "specialist", lambda: "{}")
        self.assertNotIn("decision", both)

    def test_generation_fault(self):
        for malformed in [
            "{}",
            "null",
            "[3]",
            '{"kind":"count","kind":"count"}',
            "invalid",
            '{"kind":"relative","before":0}',
        ]:
            self.assertTrue(
                qualify(
                    inspect_pair(self.receipt["audit"], malformed),
                    self.receipt["request"],
                )["review"]
            )

    def test_all_answers(self):
        out = []
        for r in self.gold:
            out.append(record(r, json.dumps(r["program"]), "translate"))
            self.assertEqual(
                record(r, " Here is my guess. " + r["answer"]["verdict"], "short")[
                    "correct"
                ],
                0,
            )
            self.assertEqual(record(r, r["answer"]["verdict"], "short")["correct"], 1)
        self.assertEqual(
            stats(out),
            dict(
                n=500,
                correct=500,
                groups=100,
                false_approval=0,
                missed_approval=0,
                ambiguous=100,
                malformed=0,
                exact=500,
            ),
        )

    def test_no_labels_in_gpu_rows(self):
        import zlib, base64, re

        nb = json.loads((here / "Two-Worlds-Field500.ipynb").read_text())
        for c in nb["cells"][1:]:
            compile("".join(c["source"]), "notebook", "exec")
        encoded = re.search(
            "b64decode\\('([A-Za-z0-9/+]+=*)'\\)", "".join(nb["cells"][1]["source"])
        ).group(1)
        data = json.loads(zlib.decompress(base64.b64decode(encoded)))
        self.assertEqual(set(data), {"short", "translate", "examples"})
        self.assertEqual(data["short"], self.prompts)
        self.assertEqual(data["translate"], self.prompts)
        self.assertTrue(
            all(set(r) == {"id", "short", "translate"} for r in self.prompts)
        )
        self.assertTrue(all(len(x) == 6 for x in data["examples"].values()))


if __name__ == "__main__":
    unittest.main()
