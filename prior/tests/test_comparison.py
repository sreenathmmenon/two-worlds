"""Check paired measurements against the actual stored control and adapter predictions."""

import json
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from twoworlds.compare import check_log
from twoworlds.seal import read


class ResultsTests(unittest.TestCase):
    def test_three_way(self):
        for split in ("dev", "blind"):
            refs = read("data/" + split + "/records.jsonl")
            inputs = read("data/" + split + "/inputs.jsonl")
            doc = json.loads(
                Path(f"evidence/{split}-adapted-comparison.json").read_text()
            )
            keys = []
            for k in ("plain", "three", "adapted"):
                cfg, digests, metrics, _, _ = check_log(
                    Path("results", split), k, inputs, refs
                )
                self.assertEqual(metrics, doc["cases"][k])
                answers = read(f"results/{split}/{k}-short.jsonl")
                hits = Counter()
                approvals = 0
                for row, resp in zip(refs, answers, strict=True):
                    label = resp["output"].strip()
                    if label == row["target"]["verdict"]:
                        hits[row["group"]] += 1
                    elif label == "SUPPORTED":
                        approvals += 1
                self.assertEqual(sum(hits.values()), metrics["accuracy"]["count"])
                self.assertEqual(
                    sum(c == 3 for c in hits.values()),
                    metrics["complete_groups"]["count"],
                )
                self.assertEqual(approvals, metrics["false_approvals"]["count"])
                if not cfg["demos"]:
                    keys.append(digests)
            self.assertEqual(keys[0], keys[1])

    def test_selection(self):
        import hashlib

        selected = json.loads(Path("evidence/audit-selection.json").read_text())
        all_rows = read("data/blind/records.jsonl")
        expected = set()
        groups = defaultdict(list)
        for family, n in [("counts", 18), ("units", 7), ("overlap", 5)]:
            keys = {r["group"] for r in all_rows if r["family"] == family}
            expected.update(
                sorted(
                    keys,
                    key=lambda k: hashlib.sha256(
                        ("two-worlds-audit:" + k).encode()
                    ).hexdigest(),
                )[:n]
            )
        self.assertEqual(sorted(expected), selected["groups"])
        for i in selected["indices"]:
            r = all_rows[i]
            groups[r["group"]].append(r["target"]["verdict"])
        self.assertEqual(set(groups), expected)
        self.assertEqual(len(selected["indices"]), 90)
        for g in groups.values():
            self.assertEqual(sorted(g), ["CONTRADICTED", "INSUFFICIENT", "SUPPORTED"])

    def test_report(self):
        html = Path("Two Worlds - Blind results.html").read_text()
        values = json.loads(html.split('id="payload">')[1].split("</script>")[0])
        self.assertEqual(len(values["models"]), 3)
        self.assertEqual(len(values["rows"]), 300)
        self.assertNotIn("Private development results", html)
        self.assertTrue(all(len(r["pred"]) == 3 for r in values["rows"]))
