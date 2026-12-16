"""Replay saved generations through the standalone production path, with no model loading."""

from second_score import prepare, read, here, folder
from reading import review_reading, retry_prompt
from verify import verify
import json


def build():
    gold = prepare()
    first = read(here / "forward51/specialist.jsonl")
    backup = read(folder / "specialist.jsonl")
    answers = {a["id"]: a["output"] for a in backup}
    consumed = set()
    rows = []
    for raw, r in zip(first, gold, strict=True):
        assert raw["id"] == r["id"]

        def second(query):
            assert r["id"] not in consumed and query == retry_prompt(
                r["evidence"], r["claim"]
            )
            consumed.add(r["id"])
            return answers[r["id"]]

        res = review_reading(raw["output"], r["evidence"], r["claim"], second)
        if res.get("facts") == r["program"]:
            verify(r["program"], res["decision"])
        rows.append(
            dict(
                id=r["id"],
                evidence=r["evidence"],
                claim=r["claim"],
                truth=r["answer"]["verdict"],
                expected=r["program"],
                reading=res,
            )
        )
    assert consumed == set(answers)
    totals = dict(
        n=len(rows),
        retried=len(consumed),
        interventions=sum(bool(r["reading"]["changes"]) for r in rows),
        correct=sum(
            r["reading"].get("decision", {}).get("verdict") == r["truth"] for r in rows
        ),
        exact=sum(r["reading"].get("facts") == r["expected"] for r in rows),
    )
    trial = json.loads((folder / "summary.json").read_bytes())["specialist"]
    for field in ["correct", "exact"]:
        assert totals[field] == trial["reviewed"][field]
    (folder / "receipts.json").write_text(
        json.dumps(dict(totals=totals, rows=rows), ensure_ascii=False, indent=2) + "\n"
    )
    print(totals)


if __name__ == "__main__":
    build()
