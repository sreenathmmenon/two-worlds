"""Fresh, focused robustness check after diagnosing the signed-threshold failure."""

from pathlib import Path
import json, random, hashlib
from fractions import Fraction
from decimal import Decimal as D
from sources import domains, dest
from benchmark import iso
from verify import key, read, verify
from proof import solve, SCHEMA

here = Path(__file__).resolve().parent
root = here.parent
path = here / "direction120"


def write(target, data):
    if target.exists():
        assert target.read_bytes() == data
    else:
        target.write_bytes(data)


def freeze():
    path.mkdir(exist_ok=True)
    rng = random.Random(9169)
    seen = {
        key(r["program"])
        for p in ["train", "gold", "desk", "sources", "bridge"]
        for r in read(root / "data" / (p + ".jsonl"))
    }
    seen.update(key(r["program"]) for r in read(here / "field500/gold.jsonl"))
    seen.update(
        tuple(sorted(r["facts"][:2]))
        for r in read(root / "prior/data/train/records.jsonl")
        if r["family"] != "overlap"
    )
    pool = {True: [], False: []}
    for domain, (code, noun) in domains.items():
        rows = json.loads((dest / (code + ".json")).read_bytes())[1]
        for country in iso:
            series = sorted(
                (r["date"], r["value"], r["country"]["value"])
                for r in rows
                if r["countryiso3code"] == country and r["value"] is not None
            )
            if len(series) < 3:
                continue
            y, u, loc = series[1]
            z, v, _ = series[-1]
            a, b = (round(D(str(x)), 1) for x in (u, v))
            sig = tuple(sorted((float(a), float(b))))
            if sig in seen or min(a, b) < 1 or abs(a - b) < D("1.1"):
                continue
            seen.add(sig)
            pool[b < a].append((domain, code, country, noun, loc, y, z, a, b))
    gold = []
    prompts = []
    for decline, choices in pool.items():
        for i, (domain, code, country, noun, loc, y, z, a, b) in enumerate(
            rng.sample(choices, 60)
        ):
            relative = i % 2 == 1
            mag = abs(Fraction(b - a)) * (100 / Fraction(a) if relative else 1)
            comp = i // 2 % 5
            factor = [0.8, 1.2][(i // 10 + i % 2) % 2]
            threshold = round(float(mag) * factor, 1)
            assert Fraction(str(threshold)) != mag
            val = Fraction(str(threshold))
            truth = [mag > val, mag < val, mag >= val, mag <= val, mag == val][comp]
            op = (
                ["<", ">", "<=", ">=", "="] if decline else [">", "<", ">=", "<=", "="]
            )[comp]
            phrase = ["over", "under", "at least", "at most", "exactly"][comp]
            unit = (
                "% relative to the earlier level" if relative else " percentage points"
            )
            verb = rng.choice(
                ["dropped", "declined", "decreased"]
                if decline
                else ["grew", "increased", "climbed"]
            )
            claim = f"Over this period, the rate {verb} by {phrase} {threshold}{unit}."
            ev = f"{loc} reported a share of {a}% for {noun} in {y}. In {z}, that figure stood at {b}%. No totals were given."
            p = dict(
                kind="relative" if relative else "points",
                before=float(a),
                after=float(b),
                early_n=None,
                late_n=None,
                op=op,
                value=(-1 if decline else 1) * threshold,
            )
            answer = solve(p)
            verify(p, answer)
            assert answer["verdict"] == ("SUPPORTED" if truth else "CONTRADICTED")
            uid = hashlib.sha256((ev + claim).encode()).hexdigest()[:16]
            gold.append(
                dict(
                    id=uid,
                    program=p,
                    answer=answer,
                    claim=claim,
                    evidence=ev,
                    domain=domain,
                    source=code + "-" + country,
                )
            )
            prompts.append(
                dict(id=uid, prompt=SCHEMA + "\nEvidence: " + ev + "\nClaim: " + claim)
            )
    assert len(gold) == 120 == len(set(r["id"] for r in gold))
    for name, data in [("prompts", prompts), ("gold", gold)]:
        write(
            path / (name + ".jsonl"),
            "".join(json.dumps(r) + "\n" for r in data).encode(),
        )
    write(
        path / "lock.json",
        json.dumps(
            {
                f: hashlib.sha256((path / f).read_bytes()).hexdigest()
                for f in ["prompts.jsonl", "gold.jsonl", "../direction.py"]
            },
            indent=2,
        ).encode(),
    )


if __name__ == "__main__":
    freeze()
