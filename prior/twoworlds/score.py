"""Local scoring only. Keep the reference files separate from inference."""

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from twoworlds.verify import C, S, U, digest, proof_ok, require

LABELS = (S, C, U)
INVALID = "INVALID"


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), "duplicate JSON keys")
    return dict(pairs)


def parse(raw, mode):
    if not isinstance(raw, str):
        return INVALID, None
    if mode == "short":
        return (raw.strip(), None) if raw.strip() in LABELS else (INVALID, None)
    try:
        obj = json.loads(raw, object_pairs_hook=unique)
        require(
            isinstance(obj, dict)
            and set(obj) == {"verdict", "worlds", "rewrite", "missing", "check"},
            "schema",
        )
        require(obj["verdict"] in LABELS and isinstance(obj["worlds"], list), "types")
        for field in ["check", "rewrite"]:
            require(isinstance(obj[field], str) and obj[field].strip(), "empty text")
        require(
            obj["missing"] is None
            or isinstance(obj["missing"], str)
            and obj["missing"].strip(),
            "missing field",
        )
        return obj["verdict"], obj
    except (ValueError, RecursionError):
        return INVALID, None


def load_predictions(file, rows):
    data = {}
    ids = {r["id"] for r in rows}
    for line in Path(file).read_text().splitlines():
        p = json.loads(line, object_pairs_hook=unique)
        require(
            p["id"] in ids and p["id"] not in data,
            "wrong split or duplicate prediction",
        )
        data[p["id"]] = p["output"]
    return data


def metric(n, d):
    return dict(count=n, total=d, percent=round(100 * n / d, 2) if d else None)


def score(rows, outputs, mode):
    groups = defaultdict(list)
    families = defaultdict(list)
    confusion = {k: Counter() for k in LABELS}
    proof = 0
    marks = {}
    for r in rows:
        truth = r["target"]["verdict"]
        got, obj = parse(outputs.get(r["id"]), mode)
        confusion[truth][got] += 1
        correct = got == truth
        groups[r["group"]].append(correct)
        families[r["family"]].append(correct)
        marks[r["id"]] = got
        if mode == "audit" and truth == U and correct and proof_ok(r, obj):
            proof += 1
    require(
        all(len(values) == 3 for values in groups.values()), "incomplete gold triple"
    )
    counts = {k: sum(v.values()) for k, v in confusion.items()}
    group_score = {k: int(all(v)) for k, v in groups.items()}
    report = dict(
        mode=mode,
        complete_groups=metric(sum(group_score.values()), len(groups)),
        accuracy=metric(sum(confusion[k][k] for k in LABELS), len(rows)),
        answerable_accuracy=metric(
            confusion[S][S] + confusion[C][C], counts[S] + counts[C]
        ),
        false_approvals=metric(
            confusion[U][S] + confusion[C][S], counts[U] + counts[C]
        ),
        missed_approvals=metric(counts[S] - confusion[S][S], counts[S]),
        invalid_or_missing=metric(
            sum(v[INVALID] for v in confusion.values()), len(rows)
        ),
        family_accuracy={k: metric(sum(v), len(v)) for k, v in families.items()},
        confusion={k: dict(v) for k, v in confusion.items()},
    )
    if mode == "audit":
        report["opposite_worlds"] = metric(proof, counts[U])
    return report, group_score, marks


def compare(rows, old, new, iterations=10000):
    # Resample whole sources. A source may contain several triples.
    clusters = defaultdict(dict)
    for r in rows:
        g = r["group"]
        clusters[tuple(r["source"])][g] = new[g] - old[g]
    values = [(sum(d.values()), len(d)) for _, d in sorted(clusters.items())]
    require(
        sum(n for _, n in values) == len(old) == len(new), "group has multiple sources"
    )
    rng = random.Random(16122026)
    diffs = []
    for _ in range(iterations):
        draw = rng.choices(values, k=len(values))
        diffs.append(100 * sum(a for a, _ in draw) / sum(n for _, n in draw))
    diffs.sort()
    return dict(
        sources=len(values),
        groups=len(old),
        gained=sum(new[k] > old[k] for k in old),
        lost=sum(new[k] < old[k] for k in old),
        tied=sum(new[k] == old[k] for k in old),
        gain_points=round(100 * (sum(new.values()) - sum(old.values())) / len(old), 2),
        bootstrap_95_points=[
            round(diffs[int((iterations - 1) * q)], 2) for q in [0.025, 0.975]
        ],
        draws=iterations,
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("split", choices=["dev", "blind"])
    p.add_argument("mode", choices=["short", "audit"])
    p.add_argument("predictions", type=Path)
    p.add_argument("--baseline", type=Path)
    args = p.parse_args()
    path = Path("data") / args.split / "records.jsonl"
    hashes = json.loads(
        Path(
            "evidence/blind.json"
            if args.split == "blind"
            else "evidence/verification.json"
        ).read_text()
    )["sha256"]
    require(digest(path.read_bytes()) == hashes[str(path)], "changed reference")
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    result, scores, marks = score(
        rows, load_predictions(args.predictions, rows), args.mode
    )
    result.update(
        split=args.split, predictions_sha256=digest(args.predictions.read_bytes())
    )
    if args.baseline:
        base, b_scores, b_marks = score(
            rows, load_predictions(args.baseline, rows), args.mode
        )
        result["baseline"] = base
        result["baseline_sha256"] = digest(args.baseline.read_bytes())
        change = compare(rows, b_scores, scores)
        change["fixed_examples"] = sum(
            b_marks[r["id"]] != r["target"]["verdict"] == marks[r["id"]] for r in rows
        )
        change["lost_examples"] = sum(
            b_marks[r["id"]] == r["target"]["verdict"] != marks[r["id"]] for r in rows
        )
        result["paired_groups"] = change
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
