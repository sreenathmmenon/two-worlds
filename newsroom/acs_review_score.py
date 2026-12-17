"""Separate diagnostic using the unchanged released review workflow on every model."""

from acs_score import check_lock, folder as source, here, read, grade, verify
from reading import retry_prompt, usable, review_reading
import json

folder = here / "acs_review"
tags = ("specialist", "plain", "three")


def selected(tag):
    todo = []
    for r, a in zip(
        read(source / "prompts.jsonl"), read(source / (tag + ".jsonl")), strict=True
    ):
        assert r["id"] == a["id"]
        if not usable(a["output"]):
            ev, cl = r["prompt"].split("\nEvidence: ", 1)[1].split("\nClaim: ")
            todo.append(dict(id=r["id"], prompt=retry_prompt(ev, cl)))
    return todo


def results():
    check_lock()
    rows = read(source / "gold.jsonl")
    totals = {}
    receipts = {}
    for tag in tags:
        expected = selected(tag)
        attempts = read(folder / (tag + ".jsonl"))
        assert [r["id"] for r in attempts] == [r["id"] for r in expected]
        table = {r["id"]: r["output"] for r in attempts}
        pending = {r["id"]: r["prompt"] for r in expected}
        details = []
        for r, a in zip(rows, read(source / (tag + ".jsonl")), strict=True):
            assert r["id"] == a["id"]

            def again(prompt):
                assert pending.pop(r["id"]) == prompt
                return table[r["id"]]

            result = review_reading(a["output"], r["evidence"], r["claim"], again)
            decision = result.get("decision", {}).get("verdict", "HOLD")
            raw = grade(r, a["output"], "translate")
            match = result.get("facts") == r["program"]
            if match:
                verify(r["program"], result["decision"])
            details.append(
                dict(
                    id=r["id"],
                    reading=result,
                    verdict=decision,
                    exact=match,
                    correct=decision == raw["gold"],
                    hold=decision == "HOLD",
                    false_approval=decision == "SUPPORTED"
                    and raw["gold"] != "SUPPORTED",
                    recovered=not raw["correct"] and decision == raw["gold"],
                    regressed=raw["correct"] and decision != raw["gold"],
                    intervention=bool(result["changes"]),
                )
            )
        assert not pending
        totals[tag] = {
            k: sum(row[k] for row in details)
            for k in (
                "exact",
                "correct",
                "false_approval",
                "recovered",
                "regressed",
                "intervention",
                "hold",
            )
        }
        totals[tag]["retried"] = len(table)
        receipts[tag] = details
    return totals, receipts


if __name__ == "__main__":
    totals, receipts = results()
    print(json.dumps(totals, indent=2))
    for name, content in [("summary", totals), ("receipts", receipts)]:
        path = folder / (name + ".json")
        if path.exists():
            assert json.loads(path.read_bytes()) == content
        else:
            path.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n")
