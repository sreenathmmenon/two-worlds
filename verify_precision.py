"""Verify candidate scores, arithmetic proofs, sealed protocols and paired non-regression."""

import hashlib, json, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parent
base = root / "newsroom/precision"


def load(name):
    return json.loads((base / (name + ".json")).read_bytes())


def run():
    if not __debug__ or sys.version_info < (3, 12):
        raise SystemExit("Use Python 3.12+ with assertions.")
    manifest = root / "PRECISION-SHA256SUMS"
    if manifest.is_file():
        for entry in manifest.read_text().splitlines():
            digest, name = entry.split("  ", 1)
            assert hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, (
                name
            )
    for cmd in [
        ["verify_results.py"],
        ["newsroom/test_precision.py"],
        ["newsroom/precision_safe_check.py"],
        ["newsroom/precision_history.py"],
        ["newsroom/precision_history.py", "--plus"],
        ["newsroom/precision_history.py", "--final"],
    ]:
        subprocess.run([sys.executable, "-BS", *cmd], cwd=root, check=True)
    import csv

    def pairs(records):
        return {
            tuple(sorted([p["before"], p["after"]])) for p in records if "before" in p
        }

    with (root / "newsroom/Two-Worlds-Translator.csv").open() as f:
        training = [json.loads(r["completion"]) for r in csv.DictReader(f)]
    assert len(training) == 1069
    seen = pairs(training)
    for suite, n in [("fresh", 60), ("energy", 48)]:
        new = pairs(
            [
                json.loads(line)["program"]
                for line in (base / suite / "gold.jsonl").read_text().splitlines()
            ]
        )
        assert len(new) == n and not new.intersection(seen)
        seen.update(new)
    frozen = load("plus-receipts")
    cases = load("final-receipts")
    results = load("final-summary")
    changes = []
    total = 0
    for key, rows in cases.items():
        for old, r in zip(frozen[key], rows, strict=True):
            assert old["id"] == r["id"]
            if old != r:
                assert key == "bls51-specialist" and r["reference"]["kind"] == "count"
                changes.append(r["id"])
        if not key.endswith("-specialist"):
            continue
        total += len(rows)
        for r in rows:
            assert r["candidate"]["review"] is True
            assert (
                r["candidate"].get("first_attempt", r["candidate"]["raw"]) == r["raw"]
            )
            assert r["candidate"]["facts"] == r["reference"], (key, r["id"])
            assert r["candidate"]["decision"]["verdict"] == r["marks"]["raw"]["gold"]
            if r["marks"]["raw"]["gold"] == "INSUFFICIENT":
                assert r["marks"]["candidate"]["proof"]
        for group, stats in results[key].items():
            for compare in ["released_to_candidate", "raw_to_candidate"]:
                assert not any(stats[compare].values()), (key, group, stats[compare])
            assert stats["candidate"]["retries"] <= stats["released"]["retries"]
    print("Changed count receipts after the external freeze", changes)
    assert len(cases["acs-specialist"]) == 153
    assert sum(r["marks"]["raw"]["invalid"] for r in cases["acs-specialist"]) == 44
    assert results["acs-specialist"]["all"]["candidate"]["retries"] == 0
    assert total == 907, total
    print(
        "Verified",
        total,
        "specialist records across ten separate suites. No paired losses.",
    )


if __name__ == "__main__":
    run()
