"""Generate, lock, and independently regrade a fixed set of denominator changes."""

from pathlib import Path
import sys, json, hashlib, random

here = Path(__file__).resolve().parent
root = here.parent
folder = here / "switch36"
sys.path.insert(0, str(root))
from proof import solve, SCHEMA
from score import grade, metrics
from verify import verify, read

# Each rate is expressed as a percentage, never as a count.
stories = [
    (
        "At the ferry terminal, bicycles made up 18% of vehicles in May and 23% in June.",
        "More bicycles crossed in June.",
        18,
        23,
        ">",
        "vehicles",
    ),
    (
        "The share of gallery visitors who rented a headset slipped from 47% last winter to 39% this winter.",
        "Fewer visitors rented a headset this winter.",
        47,
        39,
        "<",
        "visitors",
    ),
    (
        "The orchard sold 62% of its pears locally in the first season. In the second season it sold 71% locally.",
        "The number of pears sold locally fell.",
        62,
        71,
        "<",
        "pears",
    ),
    (
        "Of the maps printed, 33% went to schools last year. That share is now 25%.",
        "Schools received more maps this year.",
        33,
        25,
        ">",
        "maps printed",
    ),
    (
        "Friday's share of parcels sent by rail was 12%, compared with 17% on Saturday.",
        "The number of parcels sent by rail increased on Saturday.",
        12,
        17,
        ">",
        "parcels",
    ),
    (
        "Among festival entries, documentaries accounted for 29% in 2022 and 21% in 2023.",
        "Fewer documentaries entered in 2023.",
        29,
        21,
        "<",
        "entries",
    ),
    (
        "A makerspace repaired 56% of the clocks it received in spring and 64% in summer.",
        "The workshop repaired fewer clocks in summer.",
        56,
        64,
        "<",
        "clocks received",
    ),
    (
        "In round one, 74% of runners finished. In round two, 69% finished.",
        "The second round had more finishers.",
        74,
        69,
        ">",
        "runners",
    ),
    (
        "In March, 8% of museum tickets were free. By April that share was 11%.",
        "The museum issued more free tickets in April.",
        8,
        11,
        ">",
        "tickets",
    ),
    (
        "At a weaving cooperative, the share of rugs exported dropped from 82% in 2024 to 67% in 2025.",
        "The cooperative exported fewer rugs in 2025.",
        82,
        67,
        "<",
        "rugs",
    ),
    (
        "The share of letters handwritten was 37% in the first archive and 49% in the second.",
        "The second archive contained fewer handwritten letters.",
        37,
        49,
        "<",
        "letters",
    ),
    (
        "On the first survey day, 51% of the birds were swifts. On the second day, the figure was 42%.",
        "Observers counted more swifts on the second day.",
        51,
        42,
        ">",
        "birds",
    ),
]


def digest(b):
    return hashlib.sha256(b).hexdigest()


def freeze(name, b):
    path = folder / name
    if path.exists():
        assert path.read_bytes() == b, name
    else:
        path.write_bytes(b)


def lines(rows):
    return "".join(json.dumps(r, sort_keys=True) + "\n" for r in rows).encode()


def prepare():
    rows = []
    training = read(root / "data/train.jsonl")
    for i, (story, claim, a, b, op, unit) in enumerate(stories):
        assert not any(r["claim"] == claim or story in r["evidence"] for r in training)
        t = 100 * (7 + i)
        labels = []
        for n, m in [(None, None), (t, 2 * t), (2 * t, t)]:
            ev = story + (
                " Neither total was reported."
                if n is None
                else f" Total {unit}, in chronological order: {n} and {m}."
            )
            p = dict(
                kind="count", before=a, after=b, early_n=n, late_n=m, op=op, value=None
            )
            ans = solve(p)
            verify(p, ans)
            expect = (
                "INSUFFICIENT"
                if n is None
                else (
                    "SUPPORTED"
                    if (b * m > a * n if op == ">" else b * m < a * n)
                    else "CONTRADICTED"
                )
            )
            assert ans["verdict"] == expect
            labels.append(expect)
            rows.append(
                dict(
                    id=digest((ev + claim).encode())[:16],
                    group=f"story-{i + 1}",
                    evidence=ev,
                    claim=claim,
                    program=p,
                    answer=ans,
                )
            )
        assert len(set(labels)) == 3
    assert len(set(r["id"] for r in rows)) == 36
    random.Random(907).shuffle(rows)
    freeze("gold.jsonl", lines(rows))
    freeze(
        "prompts.jsonl",
        lines(
            [
                dict(
                    id=r["id"],
                    prompt=SCHEMA
                    + "\nEvidence: "
                    + r["evidence"]
                    + "\nClaim: "
                    + r["claim"],
                )
                for r in rows
            ]
        ),
    )
    paths = (
        [folder / n for n in ["gold.jsonl", "prompts.jsonl", "Protocol.md"]]
        + [
            here / n
            for n in [
                "switch_test.py",
                "switch_batch.py",
                "engine.py",
                "base-lock.json",
                "specialist77/checkpoint.json",
                "Two-Worlds-Translator.csv",
            ]
        ]
        + [
            root / n
            for n in [
                "data/examples.json",
                "proof.py",
                "score.py",
                "verify.py",
                "data/train.jsonl",
            ]
        ]
    )
    freeze(
        "lock.json",
        lines([{str(f.relative_to(root)): digest(f.read_bytes()) for f in paths}]),
    )
    return rows


if __name__ == "__main__":
    rows = prepare()
    print("Frozen 12 groups", digest((folder / "lock.json").read_bytes()))
    if "--lock" in sys.argv:
        sys.exit(0)
    result = {}
    for label in ["plain", "three", "specialist"]:
        outputs = read(folder / (label + ".jsonl"))
        assert [r["id"] for r in rows] == [r["id"] for r in outputs]
        scores = metrics(
            [
                grade(r, o["output"], "translate")
                for r, o in zip(rows, outputs, strict=True)
            ]
        )
        result[label] = {
            k: v for k, v in scores.items() if type(v) == int and k != "controls"
        }
        print(label, result[label])
    (folder / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
