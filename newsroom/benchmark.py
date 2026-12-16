"""Freeze an out-of-training arithmetic exercise on published percentages."""

import hashlib, json, sys, random
from decimal import Decimal as D
from fractions import Fraction as F
from collections import Counter
from sources import dest, domains, url

here = dest.parent
root = here.parent
sys.path.insert(0, str(root))
from proof import solve, SHORT, SCHEMA
from verify import key, read, verify

iso = "IND BRA CAN ARG JPN KOR AUS GBR ZAF DEU USA CHN FRA KEN IDN EGY MEX ESP PHL THA CHL NZL BGD PER VNM MYS NOR SWE ITA POL PAK TUR COL URY MAR GHA JOR PRT IRL FIN DNK NLD AUT GRC CHE BEL".split()


def digest(s):
    return hashlib.sha256(s).hexdigest()


def make():
    seen = {
        key(r["program"])
        for fn in ["train", "gold", "bridge", "desk", "sources"]
        for r in read(root / "data" / (fn + ".jsonl"))
    }
    rng = random.Random(515019)
    records, items = [], []
    for i, (domain, (code, noun)) in enumerate(domains.items()):
        raw = (dest / (code + ".json")).read_bytes()
        meta, data = json.loads(raw)
        assert meta["pages"] == 1 and len(data) == meta["total"]
        n = 0
        for country in iso[i * 4 :] + iso[: i * 4]:
            vals = sorted(
                (x["date"], x["value"], x["country"]["value"])
                for x in data
                if x["countryiso3code"] == country and x["value"] is not None
            )
            if len(vals) < 2:
                continue
            y, p, loc = vals[0]
            z, q, _ = vals[-1]
            a, b = [round(D(str(t)), 1) for t in [p, q]]
            if not 0 < a < 100 or not 0 < b < 100 or abs(a - b) < D("0.5"):
                continue
            sig = tuple(sorted((float(a), float(b))))
            if sig in seen:
                continue
            seen.add(sig)
            group = code + "-" + country
            ev = [
                f"In {loc}, the share of {noun} went from {a}% in {y} to {b}% in {z}.",
                f"{loc} reported these shares for {noun}: {y}, {a}%; {z}, {b}%.",
                f"| {loc} | Share of {noun} |\n|---|---|\n| {y} | {a}% |\n| {z} | {b}% |",
                f"The share of {noun} in {loc} was {b}% in {z}, compared with {a}% back in {y}.",
                f"{loc} · Share of {noun}. Earlier ({y}): {a}%. Later ({z}): {b}%.",
            ][n % 5]
            ev += "\nThe two population totals are withheld. Treat the displayed rates as exact."
            records.append(
                dict(
                    group=group,
                    domain=domain,
                    indicator=data[0]["indicator"]["value"],
                    source=url(code),
                    link=f"https://data.worldbank.org/indicator/{code}?locations={country}",
                    updated=meta["lastupdated"],
                    snapshot=digest(raw),
                    country=loc,
                    from_year=y,
                    to_year=z,
                    earlier=p,
                    later=q,
                    evidence=ev,
                )
            )

            def add(kind, op, value, claim, truth):
                program = dict(
                    kind=kind,
                    before=float(a),
                    after=float(b),
                    early_n=None,
                    late_n=None,
                    op=op,
                    value=value,
                )
                answer = solve(program)
                verify(program, answer)
                assert answer["verdict"] == truth
                suffix = f"\nEvidence: {ev}\nClaim: {claim}"
                items.append(
                    dict(
                        id=digest(suffix.encode())[:16],
                        group=group,
                        domain=domain,
                        claim=claim,
                        evidence=ev,
                        program=program,
                        answer=answer,
                        short=SHORT + suffix,
                        translate=SCHEMA + suffix,
                    )
                )

            up = (n + i) % 2 == 0
            add(
                "count",
                ">" if up else "<",
                None,
                "The total number of "
                + noun
                + (" increased." if up else " decreased."),
                "INSUFFICIENT",
            )
            for kind, change, unit in [
                ("points", F(b - a), " percentage points"),
                ("relative", 100 * F(b - a) / F(a), "% relative to its initial value"),
            ]:
                # One true and one false strict threshold. Vary whether the comparison is above or below.
                direction = 1 if b > a else -1
                for wanted in (True, False):
                    greater = rng.choice((True, False))
                    ratio = (
                        rng.choice([55, 70, 85])
                        if greater == wanted
                        else rng.choice([115, 130, 145])
                    )
                    threshold = max(0.1, round(float(abs(change) * ratio / 100), 1))
                    if F(str(threshold)) == abs(change):
                        threshold = round(threshold + (0.1 if ratio > 100 else -0.1), 1)
                    op = ">" if greater == (direction > 0) else "<"
                    claim = (
                        "The share "
                        + ("rose" if b > a else "fell")
                        + " by "
                        + ("more" if greater else "less")
                        + f" than {threshold}"
                        + unit
                        + "."
                    )
                    assert ((abs(change) > F(str(threshold))) == greater) == wanted
                    add(
                        kind,
                        op,
                        direction * threshold,
                        claim,
                        "SUPPORTED" if wanted else "CONTRADICTED",
                    )
            n += 1
            if n == 10:
                break
        assert n == 10, (code, n)
    assert len(set(r["id"] for r in items)) == 500
    rng.shuffle(items)
    out = here / "field500"
    out.mkdir(exist_ok=True)
    files = {}
    for name, rows in [
        ("sources", records),
        ("prompts", [{k: r[k] for k in ("id", "short", "translate")} for r in items]),
        (
            "gold",
            [
                {k: v for k, v in r.items() if k not in ["short", "translate"]}
                for r in items
            ],
        ),
    ]:
        content = "".join(
            json.dumps(r, ensure_ascii=False) + "\n" for r in rows
        ).encode()
        f = out / (name + ".jsonl")
        if f.exists():
            assert f.read_bytes() == content
        else:
            f.write_bytes(content)
        files[f.name] = digest(content)
    print(files, Counter(r["answer"]["verdict"] for r in items))
    (out / "lock.json").write_text(json.dumps(files, indent=2) + "\n")


if __name__ == "__main__":
    make()
