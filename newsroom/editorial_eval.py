"""Preselect 12 balanced triple groups by hash and compare first verdicts."""

import json, re, hashlib, collections
from briefs import prompt, answer, root, here, read

folder = here / "editorial"


def h(b):
    return hashlib.sha256(b).hexdigest()


def store(name, rows):
    f = folder / name
    data = "".join(json.dumps(r) + "\n" for r in rows).encode()
    if f.exists():
        assert f.read_bytes() == data
    else:
        f.write_bytes(data)


def setup():
    groups = collections.defaultdict(list)
    for r in read(root / "data/gold.jsonl"):
        groups[r["group"]].append(r)
    selected = []
    for kind, num in [
        (("count",) * 3, 6),
        (("count", "points", "relative"), 3),
        (("overlap",) * 3, 3),
    ]:
        candidates = [
            k
            for k, v in groups.items()
            if tuple(sorted(r["program"]["kind"] for r in v)) == kind
        ]
        for key in sorted(candidates, key=lambda k: h(k.encode()))[:num]:
            selected.extend(groups[key])
    assert len(selected) == 36 and set(
        collections.Counter(r["answer"]["verdict"] for r in selected).values()
    ) == {12}
    store(
        "prompts.jsonl",
        [dict(id=r["id"], prompt=prompt(r["evidence"], r["claim"])) for r in selected],
    )
    seen = set()
    demos = []
    for r in read(root / "data/train.jsonl"):
        if r["mode"] == "audit" and r["answer"]["verdict"] not in seen:
            seen.add(r["answer"]["verdict"])
            demos.extend(
                [
                    dict(role="user", content=prompt(r["evidence"], r["claim"])),
                    dict(role="assistant", content=answer(r["program"])),
                ]
            )
    assert len(demos) == 6
    store("demos.jsonl", demos)
    store(
        "lock.json",
        [
            {
                f: h((folder / f).read_bytes())
                for f in ["demos.jsonl", "prompts.jsonl", "Protocol.md"]
            }
        ],
    )
    return selected


if __name__ == "__main__":
    selected = setup()
    summary = {}
    for model in ["plain", "three", "editorial"]:
        f = folder / (model + ".jsonl")
        if not f.exists() or len(read(f)) != 36:
            continue
        rows = []
        for r, data in zip(selected, read(f), strict=True):
            assert r["id"] == data["id"]
            m = re.match(
                r"^[\s*#_\x60]*(SUPPORTED|CONTRADICTED|INSUFFICIENT)\b",
                data["output"],
                re.I,
            )
            pred = m.group(1).upper() if m else "INVALID"
            rows.append(
                dict(
                    id=r["id"],
                    group=r["group"],
                    verdict=pred,
                    truth=r["answer"]["verdict"],
                )
            )
        summary[model] = dict(
            correct=sum(r["verdict"] == r["truth"] for r in rows),
            invalid=sum(r["verdict"] == "INVALID" for r in rows),
            false_approvals=sum(
                r["verdict"] == "SUPPORTED" and r["truth"] != "SUPPORTED" for r in rows
            ),
            groups=sum(
                all(r["verdict"] == r["truth"] for r in rows if r["group"] == g)
                for g in {r["group"] for r in rows}
            ),
        )
    print(summary)
    if len(summary) == 3:
        (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
