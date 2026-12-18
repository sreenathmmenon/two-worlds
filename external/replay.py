"""Rescore 534 saved first responses offline. Python 3.12+, no downloads."""
from pathlib import Path
import csv
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(ROOT), str(ROOT / "newsroom")]
from score import evaluate
from verify import key, verify
from proof import solve
from precision_safe import review

READERS = ("specialist", "three", "plain")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(row, model, prose=False):
    ref = json.loads(row["ref"])
    truth = solve(ref)
    verify(ref, truth)
    assert row["label"] == truth["verdict"]
    verdict, proof, program = evaluate(row[model + "_raw"], "translate")
    if proof:
        verify(program, proof)
    assert verdict == row[model + ("_verdict" if prose else "_decision")]
    exact = verdict != "INVALID" and program == ref
    assert str(exact) == row[model + "_exact"]
    return exact, verdict


def main():
    if not __debug__:
        raise SystemExit("Enable Python assertions.")
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, path = line.split("  ", 1)
        if path.startswith("external/") or path == "external.html":
            assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    training = rows(ROOT / "newsroom/Two-Worlds-Translator.csv")
    assert len(training) == 1069
    pairs = {key(json.loads(r["completion"])) for r in training}
    full, unique, prose = [rows(HERE / p) for p in ("cases.csv", "distinct.csv", "inflation.csv")]
    assert [r for r in full if r["question"] == r["id"]] == unique
    assert (len(full), len(unique), len(prose)) == (148, 136, 42)
    lookup = {r["id"]: r for r in unique}
    assert len({(r["evidence"], r["claim"]) for r in unique}) == 136
    for r in full:
        match = lookup[r["question"]]
        for k in ["evidence", "claim", "ref", "label"] + [m + "_raw" for m in READERS]:
            assert r[k] == match[k]
    assert not any(key(json.loads(r["ref"])) in pairs for r in full + prose)
    assert sum(r["label"] == "SUPPORTED" for r in unique) == 63
    checks = {}
    print("Reader | exact | correct verdict | justified | unsupported | invalid | reviewed exact")
    for m, expected in zip(READERS, [(134,134,63,0,2,136),(115,121,63,11,0,115),(47,74,33,15,17,47)], strict=True):
        checks[m] = [check(r,m) for r in unique]
        fixed = 0
        for r in unique:
            result = review(r[m + "_raw"], r["evidence"], r["claim"])
            if "decision" in result:
                verify(result["facts"], result["decision"])
                fixed += result["facts"] == json.loads(r["ref"])
        exact, decisions = zip(*checks[m])
        scores = (sum(exact), sum(v == r["label"] for v,r in zip(decisions,unique)),
                  sum(v == r["label"] == "SUPPORTED" for v,r in zip(decisions,unique)),
                  sum(v == "SUPPORTED" != r["label"] for v,r in zip(decisions,unique)),
                  decisions.count("INVALID"), fixed)
        assert scores == expected, (m,scores)
        print(m, *scores, sep=" | ")
    paired = list(zip(checks["specialist"], checks["three"]))
    assert sum(a[0] and not b[0] for a,b in paired) == 19
    assert sum(b[0] and not a[0] for a,b in paired) == 0
    for layer, expected in [("phrase",[42,36,9]),("country",[25,23,8])]:
        groups = {}
        for r in full:
            if r["layer"] == layer:
                groups.setdefault(r["group"],[]).append(lookup[r["question"]])
        assert all(len(g)==2 and g[0]["claim"]==g[1]["claim"] for g in groups.values())
        both = [sum(all(r[m+"_exact"]=="True" for r in g) for g in groups.values()) for m in READERS]
        assert both == expected
        print(layer,"pairs with both exact",both)
    for form, expected in [("published",[21,21,0]),("ordered",[21,21,6])]:
        scores = [sum(check(r,m,True)[0] for r in prose if r["form"]==form) for m in READERS]
        assert scores == expected
        print(form,"inflation sentences",scores)
    print("Verified 408 main responses and 126 separate inflation responses.")


if __name__ == "__main__":
    main()
