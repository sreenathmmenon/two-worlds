import json
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from twoworlds.build import RESERVED, prompt
from twoworlds.seal import read, signature
from twoworlds.verify import digest, proof_ok


class BlindTests(unittest.TestCase):
    def test_files(self):
        manifest = json.loads(Path("evidence/blind.json").read_text())
        for name, h in manifest["sha256"].items():
            self.assertEqual(digest(Path(name).read_bytes()), h)

    def test_split(self):
        rows = read("data/blind/records.jsonl")
        inputs = read("data/blind/inputs.jsonl")
        sources = {
            signature(r)
            for r in read("data/editorial/audit.jsonl") + read("data/dev/records.jsonl")
        }
        sources.update(("rate", *sorted(pair)) for pair in RESERVED)
        groups = defaultdict(list)
        self.assertEqual(len(rows), 300)
        self.assertEqual(sum(r["group"].startswith("prose-") for r in rows), 60)
        for r, x in zip(rows, inputs, strict=True):
            self.assertTrue(proof_ok(r, r["target"]))
            self.assertNotIn(signature(r), sources)
            self.assertEqual(
                x, dict(id=r["id"], short=prompt(r, True), audit=prompt(r, False))
            )
            groups[r["group"]].append(r["target"]["verdict"])
        self.assertEqual(len(groups), 100)
        for v in groups.values():
            self.assertEqual(
                Counter(v), dict(SUPPORTED=1, CONTRADICTED=1, INSUFFICIENT=1)
            )
