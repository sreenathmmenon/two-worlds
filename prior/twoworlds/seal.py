"""Freeze a canonical, disjoint blind test before evaluating either model on it.

Twenty original fictional vignettes are composed here separately from the training
templates. They are not quotations or observations from external publications.
"""

import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from twoworlds.build import RESERVED, C, S, U, dump, prompt
from twoworlds.verify import definite, digest, proof_ok, require

# Each version is ordered true / false / unresolved. The two complete populations
# also supply independently checkable counterexamples for the incomplete version.
# The missing population is left free, even when one denominator is disclosed.
SCENES = [
    (
        12,
        18,
        "up",
        "A ceramics studio tracked cracked tiles. The kiln log shows 12% for spring and 18% for summer.",
        "The summer firing produced more cracked tiles than the spring firing.",
        "Both batches contained 200 tiles.",
        (200, 200),
        "Spring yielded 200 tiles and summer 100.",
        (200, 100),
        "The studio made 200 tiles in spring. The summer production line is blank.",
        (200, None),
    ),
    (
        45,
        27,
        "down",
        "The archive flagged 45% of its first shipment of negatives for cleaning. It flagged 27% of the next shipment.",
        "Fewer negatives needed cleaning the second time.",
        "The two shipments were 100 negatives apiece.",
        (100, 100),
        "After the first 100 negatives, the archive took delivery of another 200.",
        (100, 200),
        "The archive lists 100 negatives in shipment one but gives no size for shipment two.",
        (100, None),
    ),
    (
        35,
        35,
        "flat",
        "The midnight watch logged the share of occupied berths as 35% on Monday. Tuesday’s log also reads 35%.",
        "Exactly as many berths were occupied on Tuesday as on Monday.",
        "The harbour offered 60 berths each night.",
        (60, 60),
        "A new pier took capacity from 60 on Monday to 80 on Tuesday.",
        (60, 80),
        "Capacity records for those nights are unavailable.",
        (None, None),
    ),
    (
        8,
        12,
        "max",
        "A recycling depot rejected 12% of the bales in its latest consignment, up from 8% in the consignment immediately before it.",
        "The depot rejected no more bales in the latest consignment than in the previous one.",
        "The latest contained 100 bales. The previous one contained 150.",
        (150, 100),
        "There were 150 bales before and 200 in the latest load.",
        (150, 200),
        "The manifest gives 150 for the previous consignment and omits the new total.",
        (150, None),
    ),
    (
        32,
        48,
        "min",
        "The second production sheet marks 48% of printed maps for colour correction. Its predecessor marked 32%.",
        "The number needing colour correction was at least as high in the second print run.",
        "The print shop made 300 maps first and 200 next.",
        (300, 200),
        "The first run was 300 maps. The follow-up was limited to 100.",
        (300, 100),
        "The print totals were redacted.",
        (None, None),
    ),
    (
        14,
        21,
        "down",
        "On two consecutive Sundays the share of ferry riders bringing bicycles went from 14% to 21%.",
        "The second Sunday saw fewer riders with bicycles.",
        "Passenger totals, starting with the first Sunday, were 300 and 100.",
        (300, 100),
        "Each crossing day brought 100 riders in total.",
        (100, 100),
        "One hundred riders travelled on the second Sunday. No total survives for the first.",
        (None, 100),
    ),
    (
        25,
        35,
        "flat",
        "The proofreader changed 25% of the captions in the first catalogue and 35% of those in the second.",
        "The proofreader changed the same number of captions in both catalogues.",
        "The first volume had 140 captions. The second had 100.",
        (140, 100),
        "The first volume had 80 captions. The second had 100.",
        (80, 100),
        "Only the second caption total, 100, was retained.",
        (None, 100),
    ),
    (
        11,
        22,
        "up",
        "A lodge counted the proportion of its visitors who rented snowshoes. It doubled from 11% in winter one to 22% in winter two.",
        "More visitors rented snowshoes in winter two.",
        "The lodge welcomed 100 visitors each winter.",
        (100, 100),
        "Visitor numbers went from 200 to 100.",
        (200, 100),
        "The report omits both visitor totals.",
        (None, None),
    ),
    (
        68,
        51,
        "up",
        "The choir called back 51% of the latest audition pool. In the earlier round, 68% made the callback list.",
        "The latest callback list contained more people.",
        "The earlier pool had 100 people and the latest had 200.",
        (100, 200),
        "Both rounds attracted 100 people.",
        (100, 100),
        "There is no entry for the size of either audition pool.",
        (None, None),
    ),
    (
        75,
        60,
        "min",
        "Of the first intake of saplings, 75% took root. Among the next intake, 60% took root.",
        "The number taking root did not shrink in the second intake.",
        "The two intakes comprised 80 and 100 saplings in that order.",
        (80, 100),
        "The second intake contained 100 saplings, the same as the first.",
        (100, 100),
        "The nursery has a receipt for 100 saplings in the second intake only.",
        (None, 100),
    ),
    (
        5,
        15,
        "max",
        "Inspectors found scuffs on 5% of the first pallet of helmets and 15% of the second.",
        "At most as many helmets were scuffed on the second pallet as on the first.",
        "The pallets held 400 and 100 helmets respectively.",
        (400, 100),
        "The pallets held 400 and 200 helmets respectively.",
        (400, 200),
        "The packing slips were lost.",
        (None, None),
    ),
    (
        25,
        15,
        "down",
        "On the first open day, a quarter (25%) of guests chose an audio guide. On the second, the proportion was 15%.",
        "Fewer guests opted for an audio guide on day two.",
        "Guest totals were 120 on the first day and 100 on the second.",
        (120, 100),
        "Day one drew 120 guests and day two drew 200.",
        (120, 200),
        "The two attendance totals are unavailable.",
        (None, None),
    ),
    (
        62,
        31,
        "flat",
        "Inspectors marked 62% of the first fleet of rental skates for sharpening. For the second fleet, the share was 31%.",
        "Both fleets had the same number of skates marked for sharpening.",
        "The first fleet had 50 skates and the second 100.",
        (50, 100),
        "The two fleets each had 100 skates.",
        (100, 100),
        "The report lists no fleet sizes.",
        (None, None),
    ),
]
UNITS = [
    (
        50,
        45,
        "A lighting audit found LEDs in 45% of the latest sample of fittings. The previous sample had 50%. Neither sample size is available.",
        "The LED share fell by ten percent relative to its previous level.",
        "relative",
        10,
        "The LED share declined by ten percentage points.",
        "points",
        10,
        "The later sample contained fewer LED fittings.",
    ),
    (
        50,
        75,
        "Half the pitches in the opening season had electric hookups. In the next season the proportion was three quarters. The site withheld its pitch totals.",
        "The share rose by 25 percentage points.",
        "points",
        25,
        "The new share was 25 percent higher relative to the old one.",
        "relative",
        25,
        "More pitches had hookups in the second season.",
    ),
    (
        80,
        68,
        "Of the bundles entering a bindery, the fraction packed the same day fell from 80 per hundred last week to 68 per hundred this week. No volumes were printed.",
        "The same-day fraction dropped 15 percent relative to last week.",
        "relative",
        15,
        "The fall amounted to 15 percentage points.",
        "points",
        15,
        "The bindery packed fewer bundles on their day of arrival this week.",
    ),
    (
        44,
        55,
        "The first language club poll had 44% choosing a lunchtime session. The new poll shows 55%. Its author removed the participation totals from both tables.",
        "Lunchtime preference gained eleven percentage points.",
        "points",
        11,
        "The share favouring lunch went up by eleven percent relative to the first poll.",
        "relative",
        11,
        "The number of votes for lunch went up.",
    ),
]
SURVEYS = [
    (
        53,
        41,
        28,
        ["portrait", "landscape"],
        "Fifty-three artists each submitted a portfolio. Of those artists, 41 submitted a portrait and 28 submitted a landscape. Both genres were allowed.",
        [
            ("No fewer than sixteen artists submitted both genres.", "ge", 16),
            ("Fifteen or fewer artists contributed to both genres.", "le", 15),
            ("Exactly 16 artists contributed to both genres.", "eq", 16),
        ],
    ),
    (
        92,
        36,
        39,
        ["weaving", "dyeing"],
        "The craft fair issued 92 distinct badges. Weaving recorded 36 distinct badges and dyeing recorded 39. Badges could be scanned at either, both or neither.",
        [
            ("At most 36 badges appeared on both lists.", "le", 36),
            ("The two lists share at least 37 badges.", "ge", 37),
            ("The two lists have no badges in common.", "eq", 0),
        ],
    ),
    (
        125,
        91,
        64,
        ["day shift", "night shift"],
        "Of 125 volunteers on the rota, 64 covered at least one night shift. The corresponding figure for day shifts was 91. A volunteer might cover shifts of either kind.",
        [
            ("At least 30 volunteers worked both days and nights.", "ge", 30),
            ("Exactly 29 volunteers worked both kinds of shift.", "eq", 29),
            ("No more than 42 volunteers worked both kinds of shift.", "le", 42),
        ],
    ),
]


def signature(r):
    if r["family"] == "overlap":
        n, a, b = r["facts"]
        return ("survey", n, *sorted((a, b)))
    return ("rate", *sorted(r["facts"][:2]))


def item(i, fam, ctx, evidence, claim, facts, op, number, lab, worlds, rewrite):
    r = dict(
        group=f"prose-{i:02d}",
        family=fam,
        context=ctx,
        evidence=evidence,
        claim=claim,
        facts=facts,
        op=op,
        num=number,
        mode="audit",
    )
    r["id"] = digest((evidence + "\n" + claim).encode())[:16]
    r["source"] = list(signature(r))
    r["target"] = dict(
        verdict=lab,
        worlds=worlds,
        missing=(
            "Joint count." if fam == "overlap" else "Unreported population totals."
        )
        if lab == U
        else None,
        rewrite=rewrite,
        check="See the independent arithmetic in twoworlds.verify.definite.",
    )
    require(
        definite(r) == lab and proof_ok(r, r["target"]),
        "inconsistent prose key " + str(i),
    )
    return r


def world(p, q, vol):
    a, b = vol
    return [a, b, p * a // 100, q * b // 100]


def prose():
    for i, (p, q, op, e, c, t, a, f, b, u, d) in enumerate(SCENES):
        for lab, note, vol in [(S, t, a), (C, f, b), (U, u, d)]:
            pair = [world(p, q, a), world(p, q, b)] if lab == U else []
            yield item(
                i,
                "counts",
                [],
                e + " " + note,
                c,
                [p, q, *vol],
                op,
                None,
                lab,
                pair,
                f"The share changed from {p}% to {q}%.",
            )
    for i, (p, q, e, t, op, n, f, opp, m, u) in enumerate(UNITS, 13):
        for lab, c, o, k in [
            (S, t, op, n),
            (C, f, opp, m),
            (U, u, "up" if q > p else "down", None),
        ]:
            pair = (
                [
                    world(p, q, (100, 100)),
                    world(p, q, (200, 100) if q > p else (100, 200)),
                ]
                if lab == U
                else []
            )
            yield item(
                i,
                "units",
                [],
                e,
                c,
                [p, q, None, None],
                o,
                k,
                lab,
                pair,
                f"The share changed from {p}% to {q}%.",
            )
    for i, (n, a, b, ctx, e, claims) in enumerate(SURVEYS, 17):
        lo, hi = max(0, a + b - n), min(a, b)
        for lab, (c, o, k) in zip([S, C, U], claims):
            pair = []
            if lab == U:
                for x in [lo, hi]:
                    pair.append([x, a - x, b - x, n - a - b + x])
            yield item(
                i,
                "overlap",
                ctx,
                e,
                c,
                [n, a, b],
                o,
                k,
                lab,
                pair,
                f"Between {lo} and {hi} were in both groups.",
            )


def read(path):
    return list(map(json.loads, Path(path).read_text().splitlines()))


def seal():
    v1 = read("data/holdout/records.jsonl")
    train = read("data/editorial/audit.jsonl")
    dev = read("data/dev/records.jsonl")
    seen = {signature(r) for r in train + dev} | {
        ("rate", *sorted(a)) for a in RESERVED
    }
    groups = defaultdict(list)
    for r in v1:
        groups[r["group"]].append(r)
    rejected = []
    kept = []
    for g, rows in sorted(groups.items()):
        keys = {signature(r) for r in rows}
        if keys & seen:
            rejected.append(g)
        else:
            kept.extend(rows)
        seen.update(keys)
    require(
        len(rejected) == 13 and all("counts" in g for g in rejected),
        "review collision list",
    )
    retire = {"holdout-units-%03d" % i for i in range(4)} | {
        "holdout-overlap-%03d" % i for i in range(3)
    }
    result = [r for r in kept if r["group"] not in retire] + list(prose())
    linked = {}
    for r in result:
        sig = signature(r)
        require(linked.setdefault(sig, r["group"]) == r["group"], "reused blind source")
        require(proof_ok(r, r["target"]), "invalid proof")
    require(not set(linked) & {signature(r) for r in train + dev}, "leak")
    require(len({r["id"] for r in train + dev + result}) == 2580, "duplicate")
    require(
        Counter(r["family"] for r in result) == dict(counts=180, units=72, overlap=48),
        "mix",
    )
    require(
        Counter(r["target"]["verdict"] for r in result) == {S: 100, C: 100, U: 100},
        "balance",
    )
    random.Random(141226).shuffle(result)
    inputs = [
        dict(id=r["id"], short=prompt(r, True), audit=prompt(r, False)) for r in result
    ]
    folder = Path("data/blind")
    folder.mkdir(exist_ok=True)
    for name, rows in [("inputs", inputs), ("records", result)]:
        (folder / (name + ".jsonl")).write_text("".join(dump(r) + "\n" for r in rows))
    files = [
        folder / "inputs.jsonl",
        folder / "records.jsonl",
        Path("twoworlds/score.py"),
        Path("twoworlds/verify.py"),
        Path("data/editorial/TwoWorlds-Editorial.csv"),
    ]
    info = dict(
        rows=len(result),
        prose_rows=60,
        excluded_collision=rejected,
        other_replacements=sorted(retire),
        sha256={str(p): digest(p.read_bytes()) for p in files},
    )
    Path("evidence/blind.json").write_text(json.dumps(info, indent=2) + "\n")
    print("Sealed 100 blind triples, including 20 original prose groups.")


if __name__ == "__main__":
    seal()
