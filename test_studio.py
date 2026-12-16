import json, unittest, itertools, hashlib
from pathlib import Path
from proof import solve, parse, dumps, MAYBE, NO, YES, OPS
from verify import verify, read, key
from score import grade, cohorts, evaluate, valid_proof, metrics


def count(p=10, q=20, a=None, b=None, op=">"):
    return dict(kind="count", before=p, after=q, early_n=a, late_n=b, op=op, value=None)


class Studio(unittest.TestCase):
    def test_exact(self):
        for p, q, a, b, op in itertools.product(
            [0, 1, 12.5, 50, 67, 100],
            [0, 6.1, 15, 38, 100],
            [None, 1000],
            [None, 2000],
            OPS,
        ):
            x = count(p, q, a, b, op)
            verify(x, solve(x))

    def test_overlap(self):
        for n in range(1, 10):
            for a, b, k, op in itertools.product(
                range(n + 1), range(n + 1), range(n + 1), OPS
            ):
                x = dict(kind="overlap", n=n, a=a, b=b, value=k, op=op)
                verify(x, solve(x))

    def test_impossible(self):
        for d in [
            count(1, 2, 5),
            count(1, 100.1),
            count(-1, 3),
            count(a=0),
            count(True),
            count(a=True),
            count(op=""),
            dict(count(), extra="x"),
            dict(count(), kind="relative", before=0, value=0),
        ]:
            with self.assertRaises(ValueError):
                solve(d)

    def test_proofs(self):
        d = count()
        a = solve(d)
        self.assertEqual(a["verdict"], MAYBE)
        self.assertTrue(valid_proof(a, d))
        a["worlds"].reverse()
        self.assertFalse(valid_proof(a, d))
        a["worlds"].reverse()
        a["worlds"][0][0] += 1
        self.assertFalse(valid_proof(a, d))

    def test_nontrivial_equal(self):
        self.assertEqual(solve(count(31, 97, op="="))["verdict"], MAYBE)
        self.assertEqual(solve(count(31, 97, a=100, op="="))["verdict"], NO)
        self.assertEqual(solve(count(0, 97))["verdict"], YES)

    def test_failclosed(self):
        for s in [
            "null",
            "1",
            "[]",
            '{"kind":1,"kind":1}',
            "not-json",
            '{"p":NaN}',
            dumps(dict(count(), op=[])),
        ]:
            self.assertEqual(evaluate(s, "translate")[0], "INVALID")
        self.assertEqual(evaluate("VERDICT: INCORRECT\n", "native")[0], NO)
        self.assertEqual(
            evaluate("VERDICT: CORRECT\nVERDICT: INCORRECT", "native")[0], "INVALID"
        )

    def test_reference(self):
        for name, rows in cohorts().items():
            for r in rows:
                verify(r["program"], r["answer"])
                for mode, o in [
                    ("translate", dumps(r["program"])),
                    ("audit", dumps(r["answer"])),
                    ("short", r["answer"]["verdict"]),
                ]:
                    g = grade(r, o, mode)
                    self.assertTrue(g["correct"])
                    if mode != "short" and g["gold"] == MAYBE:
                        self.assertTrue(g["proof"])
            if name == "gold":
                m = metrics([grade(r, "", "short") for r in rows])
                self.assertEqual(
                    (m["n"], m["groups"], m["unknown"], m["invalid"]),
                    (204, 60, 60, 204),
                )

    def test_no_overlap(self):
        used = {key(r["program"]) for r in read("data/train.jsonl")}
        for rows in cohorts().values():
            self.assertFalse(used & {key(r["program"]) for r in rows})

    def test_frozen(self):
        for l in Path("reference/frozen.sha256").read_text().splitlines():
            digest, p = l.split("  ")
            self.assertEqual(
                hashlib.sha256(Path(p).read_bytes()).hexdigest(), digest, p
            )

    def test_inputs_only(self):
        import base64, zlib

        data = json.loads(Path("TwoWorlds-Controls.ipynb").read_text())
        src = "".join(data["cells"][1]["source"])
        prompts = json.loads(
            zlib.decompress(base64.b64decode(src.split("b64decode('")[1].split("'")[0]))
        )
        for m, n in [
            ("short", 288),
            ("audit", 240),
            ("translate", 288),
            ("native", 48),
        ]:
            self.assertEqual(len(prompts[m]), n)
            self.assertTrue(all(set(r) == {"id", m} for r in prompts[m]))


if __name__ == "__main__":
    unittest.main()
