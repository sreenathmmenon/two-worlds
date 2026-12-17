"""Exercise the live entry point against every stored first generation and retry."""

from precision_history import base, inputs, read, here, index, json, report
from precision_safe import review
from score import grade


def check():
    cases = json.loads((base / "final-receipts.json").read_bytes())
    diff = {}
    for label, rows in cases.items():
        suite, tag = label.split("-")
        if suite in ("fresh", "energy"):
            g = read(base / suite / "gold.jsonl")
            bank = read(base / suite / (tag + "-retry.jsonl"))
        else:
            _, g, out, location = next(i for i in inputs(tag) if i[0] == suite)
            bank = (
                read(base / "extra/specialist.jsonl")
                if location == "extra"
                else read(here / (location + ".jsonl"))
            )
        retry = index(bank)
        for r, gold in zip(rows, g, strict=True):
            k = r["id"]
            assert k == gold["id"]
            res = review(
                r["raw"], r["evidence"], r["claim"], lambda _: retry[k]["output"]
            )
            if res == r["candidate"]:
                continue
            assert tag != "specialist" and "hold" in res and "hold" in r["released"]
            diff.setdefault(label, []).append(
                dict(
                    id=k,
                    reason=res["hold"],
                    old=r["marks"]["candidate"]["pred"],
                    gold=r["marks"]["candidate"]["gold"],
                )
            )
            m = grade(gold, "null", "translate")
            m["retry"] = "first_attempt" in res
            r["marks"]["candidate"] = m
        assert not any(report(rows)["all"]["released_to_candidate"].values()), label
    print("Live-only additional unit holds on control readers", diff)
    print(
        "All specialist receipts identical. No new paired losses versus the released reviewer in any reader."
    )


if __name__ == "__main__":
    check()
