"""Reconstruct the season from Jolpica. Standard library only, Python 3.12+."""
import csv
import hashlib
import json
from pathlib import Path
import random
import re
import sys
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from proof import SCHEMA, solve
from verify import verify

URL = "https://api.jolpi.ca/ergast/f1/2025/results.json?limit=100"
OPS = {"At least": ">=", "More than": ">", "At most": "<=", "Fewer than": "<", "Exactly": "="}


def parser(evidence, claim):
    """Strong in-domain baseline. Only reads the two input strings."""
    numbers = [int(x.replace(",", "")) for x in re.findall(r"\b\d[\d,]*\b", evidence)]
    match = re.search(r"(at least|at most|fewer than|more than|exactly)\s+(\d+)", claim, re.I)
    if len(numbers) != 3 or not match:
        return None
    # The population must be the largest count. Retain the two sets in mention order.
    n = max(numbers)
    numbers.remove(n)
    return dict(kind="overlap", n=n, a=numbers[0], b=numbers[1],
                op=OPS[match[1].capitalize()], value=int(match[2]))


def season(cache=None):
    rounds = {}
    for offset in range(0, 500, 100):
        url = URL + (f"&offset={offset}" if offset else "")
        if cache:
            data = (cache / f"{offset:03d}.json").read_bytes()
        else:
            with urlopen(url, timeout=45) as response:
                data = response.read()
        meta = json.loads(data)["MRData"]
        assert int(meta["total"]) == 479 and int(meta["offset"]) == offset
        for race in meta["RaceTable"]["Races"]:
            key = int(race["round"])
            title, date, rows = rounds.setdefault(key, (race["raceName"], race["date"], {}))
            assert (race["raceName"], race["date"], race["season"]) == (title, date, "2025")
            for row in race["Results"]:
                driver = row["Driver"]["driverId"]
                assert driver not in rows
                rows[driver] = (int(row["grid"]), int(row["laps"]))
    assert sorted(rounds) == list(range(1, 25))
    assert sum(len(r[2]) for r in rounds.values()) == 479
    output = []
    for i, (name, date, rows) in sorted(rounds.items()):
        longest = max(laps for grid, laps in rows.values())
        front = {k for k, (grid, laps) in rows.items() if 1 <= grid <= 10}
        full = {k for k, (grid, laps) in rows.items() if laps == longest}
        observed = len(front & full)
        assert observed == sum(1 <= g <= 10 and l == longest for g, l in rows.values())
        digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
        output.append(dict(round=i, name=name, date=date, n=len(rows), a=len(front), b=len(full),
                           laps=longest, actual=observed, records_sha256=digest))
    return output


def make(events):
    rows = []
    for race in events:
        i, name, n, a, b = (race[k] for k in ("round", "name", "n", "a", "b"))
        lo, hi = max(0, a + b - n), min(a, b)
        assert lo <= race["actual"] <= hi and lo < hi
        evidence = [
            f"At the {name}, {n} drivers were listed. Of them, {a} had a top-ten grid slot and {b} completed as many laps as the winner.",
            f"The {name} result lists {n} drivers. Of those, {a} held grid positions in the top ten. The winner's lap total was matched by {b} drivers, including the winner.",
            f"{name} records show {a} drivers with top-ten grid positions and {b} with the full race distance. There were {n} drivers on the results sheet.",
            f"Of the {n} drivers in the {name} results, {a} were listed in the first ten grid places. Separately, {b} logged the same number of laps as the winner."
        ][(i-1) % 4]
        # All bounds use the displayed group sizes only. Never use observed overlap.
        pivot = max(lo+1, hi-1)
        choices = [
            [("At least",lo) if lo else ("At most",hi), ("More than",hi), ("At least",pivot)],
            [("At most",hi), ("Fewer than",lo) if lo else ("Exactly",hi+1), ("Fewer than",pivot)],
            [("More than",lo-1) if lo else ("Fewer than",hi+1), ("Exactly",hi+1), ("At most",pivot-1)],
            [("Fewer than",hi+1), ("At least",hi+1), ("More than",pivot-1)]
        ][(i-1) % 4]
        for j, (words, value) in enumerate(choices):
            claim = f"{words} {value} drivers were in both groups."
            ref = dict(kind="overlap", n=n, a=a, b=b, op=OPS[words], value=value)
            proof = solve(ref)
            verify(ref, proof)
            assert proof["verdict"] == ["SUPPORTED","CONTRADICTED","INSUFFICIENT"][j]
            rows.append(dict(id=f"gp-{i:02}-{j}", group=i, evidence=evidence,
                             claim=claim, ref=ref, label=proof["verdict"]))
    random.Random(191226).shuffle(rows)
    assert len({(r["evidence"], r["claim"]) for r in rows}) == len(rows) == 72
    return rows


def examples():
    with (ROOT/"newsroom/Two-Worlds-Translator.csv").open() as fp:
        pairs = list(csv.DictReader(fp))
    assert len(pairs) == 1069
    subset = []
    for row in pairs:
        ref = json.loads(row["completion"])
        if ref["kind"] != "overlap":
            continue
        e, c = row["prompt"].split("Evidence: ")[-1].split("\nClaim: ")
        assert parser(e, c) == ref and ref["n"] > 20
        subset.append(row)
    assert len(subset) == 204
    # In-domain three-shot control. First disjoint training example of each verdict.
    chosen = []
    seen = set()
    for label in ["SUPPORTED", "CONTRADICTED", "INSUFFICIENT"]:
        for row in subset:
            ref = json.loads(row["completion"])
            if solve(ref)["verdict"] == label and ref["n"] not in seen:
                chosen.extend([dict(role="user", content=SCHEMA+"\nEvidence: "+row["prompt"].split("Evidence: ")[-1]),
                               dict(role="assistant", content=row["completion"])])
                seen.add(ref["n"])
                break
    assert len(chosen) == 6
    return chosen


def questions(rows):
    return [dict(id=x["id"], prompt=SCHEMA+"\nEvidence: "+x["evidence"]+"\nClaim: "+x["claim"]) for x in rows]


if __name__ == "__main__":
    frozen = json.loads((HERE/"season.json").read_text())
    assert season() == frozen, "Source has changed since the snapshot"
    print("All 479 grid and lap records match the frozen race digests.")
