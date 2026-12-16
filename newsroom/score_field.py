"""Validate the prompt-only Colab archive. Never read partial batches as complete."""

import sys, json, hashlib, zipfile, csv, argparse, collections
from pathlib import Path

here = Path(__file__).resolve().parent
folder = here / "field500"
root = here.parent
sys.path.insert(0, str(root))
from proof import parse, solve, YES, NO, MAYBE
from verify import read, key, verify


def h(raw):
    return hashlib.sha256(raw).hexdigest()


def locked():
    hashes = json.loads((folder / "lock.json").read_text())
    assert (
        hashes["prompts.jsonl"]
        == "37e3e85c9e839315736ce4def6c81da5dab55fce0abc568dc6c08594c50443ab"
    )
    for name, digest in hashes.items():
        assert h((folder / name).read_bytes()) == digest
    prompts = read(folder / "prompts.jsonl")
    gold = read(folder / "gold.jsonl")
    assert len(gold) == len({r["id"] for r in prompts}) == 500
    assert all(x["id"] == y["id"] for x, y in zip(prompts, gold, strict=True))
    train = {key(r["program"]) for r in read(root / "data/train.jsonl")}

    def earlier(split):
        return {
            tuple(sorted(r["facts"][:2]))
            for r in read(root / "prior/data" / split / "records.jsonl")
            if r["family"] != "overlap"
        }

    test = {key(r["program"]) for r in gold}
    assert len(test) == 100 and not test & (train | earlier("train"))
    repeated = test & (earlier("blind") | earlier("dev") | earlier("holdout"))
    assert repeated == {(96, 99)}
    for r in gold:
        verify(r["program"], r["answer"])
    return prompts, gold


def record(r, raw, mode):
    expected = r["answer"]["verdict"]
    pred = "INVALID"
    matched = False
    if mode == "short":
        if raw.strip() in (YES, NO, MAYBE):
            pred = raw.strip()
    else:
        try:
            d = parse(raw)
            verdict = solve(d)
            if d["kind"] == "overlap":
                raise ValueError()
            matched = d == r["program"]
            pred = verdict["verdict"]
            if matched:
                verify(d, verdict)
        except (KeyError, TypeError, ValueError, ArithmeticError, RecursionError):
            pass
    return dict(
        id=r["id"],
        group=r["group"],
        domain=r["domain"],
        type=r["program"]["kind"],
        expected=expected,
        predicted=pred,
        correct=int(pred == expected),
        false_approval=int(pred == YES and expected != YES),
        exact=int(matched) if mode != "short" else None,
        raw=raw,
    )


def stats(rows):
    gr = collections.defaultdict(list)
    for r in rows:
        gr[r["group"]].append(r["correct"])
    return dict(
        n=len(rows),
        correct=sum(r["correct"] for r in rows),
        groups=sum(all(v) for v in gr.values()),
        false_approval=sum(r["false_approval"] for r in rows),
        missed_approval=sum(
            r["expected"] == YES and r["predicted"] != YES for r in rows
        ),
        ambiguous=sum(r["correct"] for r in rows if r["type"] == "count"),
        malformed=sum(r["predicted"] == "INVALID" for r in rows),
        exact=sum(r["exact"] for r in rows) if rows[0]["exact"] is not None else None,
    )


def score(path, partial=False):
    prompts, gold = locked()
    demos = json.loads((root / "data/examples.json").read_text())
    expected = {
        "plain-short",
        "three-short",
        "incumbent-short",
        "plain-translate",
        "three-translate",
        "rescue-translate",
        "large-short",
        "large-translate",
    }
    allrows = {}
    summary = {}
    skip = {r["group"] for r in gold if key(r["program"]) == (96, 99)}
    assert len(skip) == 1
    with zipfile.ZipFile(path) as z:
        assert (
            len(set(z.namelist())) == len(z.namelist())
            and sum(x.file_size for x in z.infolist()) < 50000000
        )
        for label in sorted(expected):
            name = label + ".jsonl"
            if name not in z.namelist() and partial:
                continue
            tag, mode = label.split("-")
            config = json.loads(z.read(label + ".config.json"))
            digest = config.pop("run_hash")
            assert digest == h(
                json.dumps([config, prompts], sort_keys=True).encode()
            ), label
            assert config["mode"] == mode and config["condition"] == tag
            assert config["demos"] == (demos[mode] if tag == "three" else [])
            assert not config["thinking"] and not config["sampling"]
            assert config["limit"] == (12 if mode == "short" else 160)
            assert config["revision"] == (
                "c202236235762e1c871ad0ccb60c8ee5ba337b9a"
                if tag == "large"
                else "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
            )
            if tag in ("incumbent", "rescue"):
                ref = json.loads(
                    (
                        root
                        / "reference"
                        / ("incumbent.json" if tag == "incumbent" else "recovery.json")
                    ).read_text()
                )
                assert config["adapter_sha256"] == ref.get(
                    "adapter_sha256", ref.get("adapter_model.safetensors")
                )
                assert config["adapter_config_sha256"] == ref.get(
                    "adapter_config_sha256", ref.get("adapter_config.json")
                )
            raw = [json.loads(l) for l in z.read(name).splitlines()]
            assert len(raw) == 500 and all(
                t["run_hash"] == digest and t["id"] == r["id"]
                for t, r in zip(raw, gold, strict=True)
            )
            rows = [
                record(r, t["output"], mode) for r, t in zip(gold, raw, strict=True)
            ]
            allrows[label] = rows
            summary[label] = dict(
                stats(rows),
                excluding_repeated=stats([r for r in rows if r["group"] not in skip]),
                domains={
                    d: stats([r for r in rows if r["domain"] == d])
                    for d in sorted(set(r["domain"] for r in rows))
                },
                types={
                    t: stats([r for r in rows if r["type"] == t])
                    for t in ("points", "relative", "count")
                },
            )
            print(label, stats(rows))
    if partial:
        return
    assert set(allrows) == expected
    paired = {}
    for mode, tag in [("short", "incumbent"), ("translate", "rescue")]:

        def passed(name):
            group = collections.defaultdict(list)
            for r in allrows[name + "-" + mode]:
                group[r["group"]].append(r["correct"])
            assert len(group) == 100 and all(len(v) == 5 for v in group.values())
            return {k for k, v in group.items() if all(v)}

        a = passed(tag)
        for other in ("plain", "three", "large"):
            b = passed(other)
            w, l = len(a - b), len(b - a)
            n = w + l
            paired[tag + " vs " + other] = dict(
                group_wins=w, group_losses=l, group_ties=100 - n
            )
    (folder / "summary.json").write_text(
        json.dumps(
            dict(zip_sha256=h(path.read_bytes()), summary=summary, paired=paired),
            indent=2,
        )
        + "\n"
    )
    with (folder / "verdicts.csv").open("w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["condition"] + list(next(iter(allrows.values()))[0])[:-1]
        )
        writer.writeheader()
        for label, rows in allrows.items():
            for r in rows:
                writer.writerow(
                    dict(condition=label, **{k: v for k, v in r.items() if k != "raw"})
                )
    print(paired)
    return allrows


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "path", type=Path, nargs="?", default=folder / "tw2-Field500.zip"
    )
    parser.add_argument("--partial", action="store_true")
    args = parser.parse_args()
    score(args.path, args.partial)
