import csv
import hashlib
import json
import unittest
from copy import deepcopy
from pathlib import Path

from twoworlds.editorial import check_linked, generate
from twoworlds.score import INVALID, compare, parse, score


class EditorialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.pairs = generate()

    def test_export(self):
        path = Path("data/editorial/TwoWorlds-Editorial.csv")
        self.assertEqual(
            hashlib.sha256(path.read_bytes()).hexdigest(),
            json.loads(Path("evidence/editorial.json").read_text())["sha256"],
        )
        with path.open(newline="") as f:
            self.assertEqual(list(csv.DictReader(f)), self.pairs)
        self.assertEqual(
            list(
                map(
                    json.loads,
                    Path("data/editorial/audit.jsonl").read_text().splitlines(),
                )
            ),
            self.rows,
        )

    def test_distinct(self):
        for split in ["dev", "holdout"]:
            other = list(
                map(
                    json.loads,
                    Path("data", split, "records.jsonl").read_text().splitlines(),
                )
            )
            for k in ["context", "source"]:
                self.assertTrue(
                    {tuple(r[k]) for r in self.rows}.isdisjoint(
                        tuple(r[k]) for r in other
                    )
                )

    def test_corruption(self):
        n = 0
        for r in self.rows:
            if "ratio" not in r:
                continue
            altered = deepcopy(r)
            if r["ratio"]:
                altered["ratio"][0] += 3
            else:
                altered["target"]["worlds"][0][3] += 1
            with self.assertRaises(ValueError):
                check_linked(altered)
            n += 1
        self.assertEqual(n, 600)


class ScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(
            map(json.loads, Path("data/dev/records.jsonl").read_text().splitlines())
        )

    def test_perfect_reference(self):
        ref = {r["id"]: json.dumps(r["target"]) for r in self.rows}
        report, groups, _ = score(self.rows, ref, "audit")
        self.assertEqual(report["complete_groups"]["count"], 60)
        self.assertEqual(report["opposite_worlds"]["count"], 60)
        self.assertEqual(
            compare(self.rows, groups, groups, 100)["bootstrap_95_points"], [0, 0]
        )

    def test_missing(self):
        report, groups, _ = score(self.rows, {}, "short")
        self.assertEqual(sum(groups.values()), 0)
        self.assertEqual(report["invalid_or_missing"]["count"], 180)

    def test_all_support(self):
        report, groups, _ = score(
            self.rows, {r["id"]: "SUPPORTED" for r in self.rows}, "short"
        )
        self.assertEqual(report["false_approvals"]["count"], 120)
        self.assertEqual(sum(groups.values()), 0)

    def test_strict(self):
        self.assertEqual(parse("SUPPORTED or CONTRADICTED", "short")[0], INVALID)
        self.assertEqual(
            parse('{"verdict":"SUPPORTED","verdict":"CONTRADICTED"}', "audit")[0],
            INVALID,
        )
        self.assertEqual(parse("SUPPORTED", "audit")[0], INVALID)
