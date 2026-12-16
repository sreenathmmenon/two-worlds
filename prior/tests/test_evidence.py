"""Regression checks for impossibility, open bounds, schema drift and leakage."""

import json
import unittest
from copy import deepcopy
from pathlib import Path

from twoworlds.build import create
from twoworlds.verify import definite, proof_ok, verify, verify_record, world_truth


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(
            map(json.loads, Path("data/train/records.jsonl").read_text().splitlines())
        )
        cls.u = next(
            r for r in cls.rows if r["family"] == "counts" and r["target"]["worlds"]
        )
        cls.s = next(
            r for r in cls.rows if r["family"] == "overlap" and r["target"]["worlds"]
        )

    def test_files(self):
        self.assertEqual(
            verify(), json.loads(Path("evidence/verification.json").read_text())
        )

    def test_regenerate(self):
        for split, rows in create().items():
            path = Path("data") / split / "records.jsonl"
            self.assertEqual(rows, list(map(json.loads, path.read_text().splitlines())))

    def test_equal_rates(self):
        self.assertEqual(
            definite(dict(family="counts", facts=[32, 32, None, None], op="up")),
            "INSUFFICIENT",
        )

    def test_zero(self):
        for op, truth in [
            ("up", "SUPPORTED"),
            ("max", "CONTRADICTED"),
            ("flat", "CONTRADICTED"),
        ]:
            self.assertEqual(
                definite(dict(family="counts", facts=[0, 25, None, None], op=op)), truth
            )

    def test_divisibility(self):
        self.assertEqual(
            definite(dict(family="counts", facts=[7, 13, 100, None], op="flat")),
            "CONTRADICTED",
        )
        self.assertEqual(
            definite(dict(family="counts", facts=[7, 13, 100, None], op="up")),
            "SUPPORTED",
        )

    def test_survey_bounds(self):
        for op, n, v in [
            ("ge", 30, "SUPPORTED"),
            ("eq", 29, "CONTRADICTED"),
            ("eq", 30, "INSUFFICIENT"),
        ]:
            self.assertEqual(
                definite(dict(family="overlap", facts=[100, 80, 50], op=op, num=n)), v
            )

    def test_duplicate_world(self):
        for r in [self.s, self.u]:
            a = deepcopy(r["target"])
            a["worlds"][1] = a["worlds"][0]
            self.assertFalse(proof_ok(r, a))

    def test_mutated_proofs(self):
        count = 0
        for r in self.rows:
            if not r["target"]["worlds"]:
                continue
            a = deepcopy(r["target"])
            a["worlds"][0][2] += 1
            self.assertFalse(proof_ok(r, a))
            a = deepcopy(r["target"])
            a["worlds"].reverse()
            self.assertFalse(proof_ok(r, a))
            count += 1
        self.assertEqual(count, 500)

    def test_drift(self):
        for r in self.rows:
            z = deepcopy(r)
            z["target"]["verdict"] = "CORRUPTED"
            with self.assertRaises(ValueError):
                verify_record(z)
        z = deepcopy(self.u)
        z["evidence"] += " 99"
        with self.assertRaises(ValueError):
            verify_record(z)

    def test_supports_alternate_valid_proofs(self):
        r = dict(family="counts", facts=[20, 25, None, None], op="up")
        self.assertTrue(world_truth(r, [200, 200, 40, 50]))
        self.assertFalse(world_truth(r, [100, 60, 20, 15]))
        with self.assertRaises(ValueError):
            world_truth(r, [100, 61, 20, 15])

    def test_no_prior_examples(self):
        forbidden = {
            (20, 25),
            (10, 20),
            (40, 50),
            (30, 40),
            (20, 40),
            (25, 30),
            (50, 60),
            (20, 30),
            (0, 25),
            (0, 2),
            (65, 70),
            (5, 8),
        }
        for r in self.rows:
            if r["family"] == "overlap":
                self.assertNotIn(
                    r["facts"],
                    [[100, 80, 50], [70, 45, 40], [120, 65, 70], [90, 80, 30]],
                )
            else:
                self.assertNotIn(tuple(r["facts"][:2]), forbidden)


if __name__ == "__main__":
    unittest.main()
