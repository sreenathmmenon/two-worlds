"""Reconstruct all comparisons using saved generations and clearly separated retry banks."""

from precision_eval import (
    here,
    read,
    index,
    compare as first_version,
    report,
    json,
    sys,
    grade,
    metrics,
)
from reading import retry_prompt, usable
from precision_plus_eval import compare as final_version
from hashlib import sha256

base = here / "precision"


def inputs(tag="specialist"):
    for name, out, bank in [
        ("acs", "acs/" + tag, "acs_review/" + tag),
        ("forward51", "forward51/specialist", "second51/specialist"),
        ("bls51", "bls51/specialist", "extra"),
        ("data", "specialist77/heldout-specialist", "retry/specialist"),
        ("direction120", "specialist77/direction-specialist", "retry/specialist"),
        ("switch36", "switch36/specialist", "retry/specialist"),
        ("transfer84", "transfer84/specialist", "extra"),
        ("field500", "specialist77/counts-specialist", "extra"),
    ]:
        if tag != "specialist" and name != "acs":
            continue
        g = index(
            read(here.parent / "data/gold.jsonl")
            if name == "data"
            else read(here.parent / "data/bridge.jsonl")
            + read(here.parent / "data/sources.jsonl")
            if name == "transfer84"
            else json.loads((here / "bls51/report.json").read_bytes())["rows"]
            if name == "bls51"
            else read(here / name / "gold.jsonl")
        )
        out = read(here / (out + ".jsonl"))
        gold = [g[o["id"]] for o in out]
        if name == "field500":
            prompts = read(here / "proof100/translate.jsonl")
            assert all(
                r["prompt"].endswith(
                    "\nEvidence: "
                    + g[r["id"]]["evidence"]
                    + "\nClaim: "
                    + g[r["id"]]["claim"]
                )
                for r in prompts
            )
            name = "counts100"
        yield name, gold, out, bank


def extra():
    folder = base / "extra"
    folder.mkdir()
    with (folder / "prompts.jsonl").open("x") as f:
        for name, gold, out, bank in inputs():
            if bank != "extra":
                continue
            for r, o in zip(gold, out, strict=True):
                if not usable(o["output"]):
                    print(
                        json.dumps(
                            dict(
                                id=r["id"],
                                prompt=retry_prompt(r["evidence"], r["claim"]),
                            )
                        ),
                        file=f,
                    )


def checkseal(f):
    for name, h in json.loads((base / f / "seal.json").read_bytes()).items():
        assert sha256((here.parent / name).read_bytes()).hexdigest() == h, name


def with_counts(gold, outputs, retries):
    from precision_final import review
    from verify import verify

    rows = final_version(gold, outputs, retries)
    bank = index(retries) if retries is not None else {}
    for row, case in zip(gold, rows, strict=True):
        key = row["id"]
        result = review(
            case["raw"],
            row["evidence"],
            row["claim"],
            (lambda _: bank[key]["output"]) if retries is not None else None,
        )
        if result == case["candidate"]:
            continue
        assert result["facts"]["kind"] == "count"
        verify(result["facts"], result["decision"])
        case["candidate"] = result
        mark = grade(
            dict(row, group=row.get("group", key)),
            json.dumps(result["facts"]),
            "translate",
        )
        mark["retry"] = "first_attempt" in result
        case["marks"]["candidate"] = mark
    return rows


def run(preview=False, plus=False, final=False):
    plus = plus or final
    prefix = "final-" if final else "plus-" if plus else ""
    compare = with_counts if final else final_version if plus else first_version
    results = {}
    detail = {}
    for tag in ["specialist", "plain", "three"]:
        for name, gold, out, bank in inputs(tag):
            retries = (
                (None if preview else read(base / "extra/specialist.jsonl"))
                if bank == "extra"
                else read(here / (bank + ".jsonl"))
            )
            cases = compare(gold, out, retries)
            detail[name + "-" + tag] = cases
        for suite in [] if preview else (["fresh", "energy"] if plus else ["fresh"]):
            checkseal(suite)
            d = base / suite
            gold = read(d / "gold.jsonl")
            predictions = read(d / (tag + ".jsonl"))
            backup = read(d / (tag + "-retry.jsonl"))
            assert [r["id"] for r in predictions if not usable(r["output"])] == [
                r["id"] for r in backup
            ]
            detail[suite + "-" + tag] = compare(
                read(d / "gold.jsonl"),
                read(d / (tag + ".jsonl")),
                read(d / (tag + "-retry.jsonl")),
            )
    for name, rows in detail.items():
        stats = report(rows)
        results[name] = stats
        s = stats["all"]
        print(
            name,
            *[
                "/".join(
                    str(s[t][k])
                    for k in (
                        "correct",
                        "exact",
                        "invalid",
                        "false_approval",
                        "retries",
                    )
                )
                for t in ("raw", "released", "candidate")
            ],
            {k: len(v) for k, v in s["released_to_candidate"].items() if v},
        )
        if "points" in stats:
            print(
                "  pp",
                *[
                    stats["points"][t]["correct"]
                    for t in ("raw", "released", "candidate")
                ],
            )
    if not preview:
        for name in ["fresh", "extra", "reword"]:
            checkseal(name)
        d = base / "reword"
        _, gold, orig, _ = next(inputs())
        alternate = index(read(d / "specialist.jsonl"))
        marks = [
            [grade(r, bank[r["id"]]["output"], "translate") for r in gold]
            for bank in (index(orig), alternate)
        ]
        results["prompt_experiment"] = dict(
            original=metrics(marks[0]),
            alternate=metrics(marks[1]),
            losses={
                k: [a["id"] for a, b in zip(*marks) if a[k] and not b[k]]
                for k in ["correct", "exact"]
            },
        )
        for name, obj in [("summary", results), ("receipts", detail)]:
            data = (
                json.dumps(
                    obj,
                    ensure_ascii=False,
                    sort_keys=True,
                    indent=2 if name == "summary" else None,
                )
                + "\n"
            )
            f = base / (prefix + name + ".json")
            if f.exists():
                assert f.read_bytes() == data.encode(), name
            else:
                f.write_text(data)
    return detail


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require assertions")
    if "--prepare" in sys.argv:
        extra()
    else:
        run("--preview" in sys.argv, "--plus" in sys.argv, "--final" in sys.argv)
