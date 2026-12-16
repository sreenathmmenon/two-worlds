import unittest
from gate import inspect_pair
from proof import dumps, solve
from test_studio import count


class Review(unittest.TestCase):
    def test_use_only_checked_worlds(self):
        facts = count()
        a = solve(facts)
        self.assertTrue(
            inspect_pair(dumps(a), dumps(facts))["proof_source"].startswith("Adaption")
        )
        a["worlds"].reverse()
        z = inspect_pair(dumps(a), dumps(facts))
        self.assertEqual(z["proof_source"], "exact checker")
        self.assertEqual(z["decision"], solve(facts))
        a["worlds"][0][0] = 0
        self.assertTrue(inspect_pair(dumps(a), dumps(facts))["review"])

    def test_malformed(self):
        valid = dumps(solve(count()))
        for invalid in ("{}", '{"verdict":"INSUFFICIENT"}', "null", "[]", "oops"):
            self.assertTrue(inspect_pair(invalid, dumps(count()))["review"])
            self.assertNotIn("decision", inspect_pair(valid, invalid))

    def test_disagreement(self):
        wrong = dumps(solve(count(a=100, b=100)))
        self.assertEqual(inspect_pair(wrong, dumps(count()))["status"], "disagreement")
        self.assertTrue(inspect_pair(wrong, dumps(count()))["review"])


class RecordedCases(unittest.TestCase):
    def test_real_disagreement(self):
        import json
        from pathlib import Path
        from editor import check

        rows = json.loads(Path("reference/tw2-Live.json").read_text())["outputs"]
        expected = ["INSUFFICIENT", "SUPPORTED", "CONTRADICTED"] * 2
        for row, verdict in zip(rows, expected, strict=True):
            replay = check(
                row["evidence"], row["claim"], row["raw_adaption"], row["raw_colab"]
            )
            self.assertEqual(replay, row)
            self.assertEqual(row["result"]["decision"]["verdict"], verdict)
        self.assertTrue(rows[-1]["result"]["review"])
        self.assertEqual(rows[-1]["result"]["status"], "disagreement")
        self.assertEqual(json.loads(rows[-1]["raw_adaption"])["verdict"], "SUPPORTED")
        self.assertEqual(rows[3]["result"]["proof_source"], "Adaption A, verified")

    def test_replay_frozen_case(self):
        from editor import check, recorded

        row = check(*recorded("5d157fc9986af62e"))
        self.assertTrue(row["result"]["review"])
        self.assertEqual(row["result"]["proof_source"], "exact checker")
        self.assertEqual(row["result"]["decision"]["verdict"], "INSUFFICIENT")
