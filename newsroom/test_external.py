"""Release checks for paired approvals, source transfer and the public report."""

import csv, json, unittest, hashlib, random, math
from collections import Counter
from decimal import Decimal

from acs_score import build, check_lock, folder, grade, read, root, score
from acs_rounding import examples
from acs_review_score import results


class ExternalChecks(unittest.TestCase):
    def test_unchanged_sample(self):
        check_lock()
        cases = build()
        self.assertEqual(len(cases), 153)
        self.assertEqual(set(Counter(c["group"] for c in cases).values()), {3})
        self.assertEqual(
            Counter(c["answer"]["verdict"] for c in cases),
            dict(SUPPORTED=51, CONTRADICTED=51, INSUFFICIENT=51),
        )
        self.assertEqual(len({c["id"] for c in cases}), 153)
        self.assertEqual(score()["training_rate_pair_overlap"], [])

    def test_interval_correction(self):
        original = json.loads((folder / "pre-run-lock.json").read_bytes())
        corrected = json.loads((folder / "lock.json").read_bytes())
        self.assertEqual(original.keys(), corrected.keys())
        name = "newsroom/acs_score.py"
        self.assertEqual([k for k in corrected if corrected[k] != original[k]], [name])
        code = (root / name).read_bytes()
        self.assertEqual(code.count(b"dist[9749]"), 1)
        self.assertEqual(
            hashlib.sha256(code.replace(b"dist[9749]", b"dist[974]")).hexdigest(),
            original[name],
        )
        with (folder / "decisions.csv").open() as f:
            rows = list(csv.DictReader(f))
        grouped = {}
        for row in rows:
            group = row["case"].rsplit("-", 1)[0]
            grouped.setdefault(group, Counter())[row["model"]] += (
                row["reference"] == row["prediction"]
            )
        scores = score()
        for base in ["plain", "three"]:
            values = [
                grouped[g]["specialist"] - grouped[g][base] for g in sorted(grouped)
            ]
            gen = random.Random(20261217)
            sampled = sorted(
                sum(values[int(gen.random() * len(values))] for _ in values)
                for _ in range(10000)
            )
            limits = [sampled[math.ceil(q * len(sampled)) - 1] for q in [0.025, 0.975]]
            self.assertEqual(
                scores["gain_over_" + base]["percentile_interval_net"], limits
            )
            self.assertLessEqual(limits[0], sum(values))
            self.assertGreaterEqual(limits[1], sum(values))

    def test_unrounded_witnesses(self):
        items = examples()
        self.assertEqual(sum(x["different"] for x in items.values()), 15)
        with (folder / "source.csv").open() as f:
            for r in csv.DictReader(f):
                w = items[r["jurisdiction"]]
                x, y = Decimal(w["before"]), Decimal(w["after"])
                for v, col in [
                    (x, "display_2023"),
                    (y, "display_2024"),
                    (y - x, "published_difference"),
                ]:
                    self.assertLess(abs(v - Decimal(r[col])), Decimal("0.05"))

    def test_first_pass_export(self):
        with (folder / "decisions.csv").open() as f:
            records = list(csv.DictReader(f))
        self.assertEqual(len(records), 459)
        index = {(x["model"], x["case"]): x for x in records}
        self.assertEqual(len(index), 459)
        for tag in ("plain", "three", "specialist"):
            for raw, case in zip(read(folder / (tag + ".jsonl")), build(), strict=True):
                mark = grade(case, raw["output"], "translate")
                row = index[tag, case["id"]]
                self.assertEqual(row["draft"], case["claim"])
                self.assertEqual(row["reference"], mark["gold"])
                self.assertEqual(row["prediction"], mark["pred"])
                self.assertEqual(row["exact_fields"], str(mark["exact"]))

    def test_replay_keeps_first_response(self):
        summary, receipt = results()
        self.assertEqual(
            summary,
            json.loads((folder.parent / "acs_review/summary.json").read_bytes()),
        )
        for tag, items in receipt.items():
            for raw, item in zip(read(folder / (tag + ".jsonl")), items, strict=True):
                reading = item["reading"]
                self.assertEqual(raw["id"], item["id"])
                self.assertEqual(
                    raw["output"], reading.get("first_attempt", reading["raw"])
                )

    def test_approval_intersection_and_embedded_data(self):
        page = (root / "index.html").read_text()
        self.assertEqual(page, (root / "Start here.html").read_text())
        data = json.JSONDecoder().raw_decode(page.split("const data=", 1)[1])[0]
        self.assertEqual(
            data["score"], json.loads((root / "scorecard.json").read_bytes())
        )
        self.assertEqual(len(data["census"]), 153)
        self.assertEqual(data["witness"], examples())
        sets = []
        for tag, supported in [("three", 5), ("specialist", 13)]:
            selected = [r for r in data["later"] if r[tag]["verdict"] == "SUPPORTED"]
            self.assertEqual(len(selected), 13)
            self.assertEqual(
                sum(x["answer"]["verdict"] == "SUPPORTED" for x in selected), supported
            )
            sets.append({r["id"] for r in selected})
        self.assertEqual(len(sets[0] & sets[1]), 1)


if __name__ == "__main__":
    unittest.main()
