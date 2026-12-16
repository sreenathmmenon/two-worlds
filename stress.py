"""Additional difficult editorial cases, specified after first recovery scoring."""

from field import row
from proof import solve, dumps
from verify import read, key
from pathlib import Path
import random, json, hashlib

groups = [
    (
        17.3,
        21.7,
        ">",
        "By the end of the season the proportion of theatre seats occupied by students was 21.7%. It had opened at 17.3%.",
        "More seats went to students on the last night than on opening night.",
        [
            "On opening night the venue released 1000 seats and on the final night it released 2000.",
            "The first allocation was 3000 seats, the last 1000.",
            "Seat allocations were omitted.",
        ],
    ),
    (
        8.3,
        6.7,
        "<",
        "Desk note — the library delayed 8.3% of orders last term and 6.7% this term.",
        "We delayed fewer orders this term.",
        [
            "Both terms had 2000 orders.",
            "There were 1000 orders last term, then 3000.",
            "Total orders last term numbered 2000. This term's volume wasn't disclosed.",
        ],
    ),
    (
        34.7,
        43.1,
        "<=",
        "In the archive, 34.7 percent of the old collection bears a stamp. The equivalent figure for the new collection is 43.1 percent.",
        "There are no more stamped items in the new collection than in the old one.",
        [
            "The old collection has 4000 items, the new one 2000.",
            "Each collection contains 1000 items.",
            "The archive did not give either collection size.",
        ],
    ),
    (
        6.4,
        12.8,
        "=",
        "Before renovation, 6.4% of hotel rooms had a sea view. After the work, 12.8% did.",
        "The number of rooms facing the sea was unchanged.",
        [
            "The room inventory shrank from 500 to 250.",
            "Room inventory stayed at 500.",
            "Management won't disclose room inventory.",
        ],
    ),
    (
        91.2,
        45.6,
        ">=",
        "Only 45.6% of the latest harvest was export grade. Last season's proportion was 91.2%, measured by crates.",
        "The number of export-grade crates has at least held steady.",
        [
            "We shipped 500 crates in total last season and 1000 this time.",
            "Both harvests yielded 1000 crates.",
            "This season's harvest totalled 1000 crates. Last year's total was withheld.",
        ],
    ),
    (
        15.8,
        31.6,
        ">",
        "Half-year update from a coding club. Of the applications received, the fraction accepted went from 15.8% to 31.6%.",
        "In headcount terms, this intake was bigger.",
        [
            "We received 500 applications in each intake, one per person.",
            "We received 1000 applications for the first intake and 500 for the next, one per person.",
            "Application volumes were omitted. Each person submitted just once.",
        ],
    ),
    (
        38.2,
        30.7,
        "<",
        "The follow-up found a 30.7% share for rail travel, against an initial 38.2%. We count trips, not kilometres.",
        "The volume of rail trips went down.",
        [
            "There were 3000 trips at baseline and 1000 at follow-up.",
            "Trips doubled from 1000 to 2000.",
            "Neither overall trip volume was published.",
        ],
    ),
    (
        2.3,
        4.9,
        ">",
        "Editorial note. Team 7 monitored returns. Week one had a 2.3% return rate. Week two had 4.9%.",
        "Week two saw more products returned.",
        [
            "Each week covered 1000 products.",
            "Week one covered 5000 products. Just 1000 were tracked in week two.",
            "The number of products tracked each week is absent.",
        ],
    ),
]
surveys = [
    (
        713,
        421,
        387,
        "A festival counted 713 unique visitors, including 421 who watched a film and 387 who saw a play. Attending both was allowed.",
        "visitors watched a film and saw a play",
    ),
    (
        640,
        520,
        295,
        "In a batch of 640 staff surveys, remote work was selected 520 times and flexitime 295 times. Staff could tick either box, neither or both.",
        "respondents selected both options",
    ),
    (
        1210,
        632,
        955,
        "Of 1210 people on our mailing list, 632 opened the newsletter. The promotion reached 955 of those same 1210 people. No individual cross-tabulation is available.",
        "people opened the newsletter and received the promotion",
    ),
    (
        927,
        525,
        713,
        "A gym's 927 members include 525 swimmers and 713 runners. These activities can overlap. There is no information on who does neither.",
        "members both swim and run",
    ),
]


def create():
    rows = []
    for i, (p, q, op, ev, claim, extras) in enumerate(groups):
        totals = [
            [(1000, 2000), (3000, 1000), (None, None)],
            [(2000, 2000), (1000, 3000), (2000, None)],
            [(4000, 2000), (1000, 1000), (None, None)],
            [(500, 250), (500, 500), (None, None)],
            [(500, 1000), (1000, 1000), (None, 1000)],
            [(500, 500), (1000, 500), (None, None)],
            [(3000, 1000), (1000, 2000), (None, None)],
            [(1000, 1000), (5000, 1000), (None, None)],
        ][i]
        for (a, b), extra in zip(totals, extras, strict=True):
            d = dict(
                kind="count", before=p, after=q, early_n=a, late_n=b, op=op, value=None
            )
            rows.append(row("desk-", i, ev + " " + extra, claim, d))
    for i, (n, a, b, ev, s) in enumerate(surveys):
        for op, t, word in [
            (">=", a + b - n, "At least"),
            (">", min(a, b), "More than"),
            ("=", (min(a, b) + a + b - n) // 2, "Exactly"),
        ]:
            d = dict(kind="overlap", n=n, a=a, b=b, op=op, value=t)
            rows.append(row("desk-", i + 8, ev, f"{word} {t} {s}.", d))
    for j in range(0, 36, 3):
        assert [r["answer"]["verdict"] for r in rows[j : j + 3]] == [
            "SUPPORTED",
            "CONTRADICTED",
            "INSUFFICIENT",
        ]
    assert not {key(r["program"]) for r in rows} & {
        key(r["program"])
        for f in ["train", "gold", "sources", "bridge"]
        for r in read("data/" + f + ".jsonl")
    }
    random.Random(5729).shuffle(rows)
    Path("data/desk.jsonl").write_text("".join(dumps(r) + "\n" for r in rows))
    x = [{"id": r["id"], "translate": r["input"]["translate"]} for r in rows]
    y = [
        {"id": r["id"], "translate": r["input"]["translate"]}
        for r in read("data/gold.jsonl")
    ]
    Path("data/desk-test.json").write_text(dumps(x + y))
    print(hashlib.sha256(Path("data/desk-test.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    create()
