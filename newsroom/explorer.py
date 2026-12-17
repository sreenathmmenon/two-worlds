"""Make an offline, self-contained article with a claim-level audit trail."""

from score_field import score, folder, locked, read
from pathlib import Path
import json


def build():
    outputs = score(folder / "tw2-Field500.zip")
    summary = json.loads((folder / "summary.json").read_bytes())
    _, gold = locked()
    source = {r["group"]: r for r in read(folder / "sources.jsonl")}
    rows = [
        dict(
            r,
            link=source[r["group"]]["source"],
            observation={
                key: source[r["group"]][key]
                for key in ("country", "from_year", "earlier", "to_year", "later")
            },
            runs={
                k: {a: items[i][a] for a in ("raw", "correct", "predicted", "exact")}
                for k, items in outputs.items()
            },
        )
        for i, r in enumerate(gold)
    ]
    data = json.dumps(
        dict(rows=rows, summary=summary["summary"]),
        ensure_ascii=False,
        separators=(",", ":"),
    ).replace("<", "\\u003c")
    page = (
        Path(__file__)
        .with_name("explorer.template")
        .read_text()
        .replace("DATA_GOES_HERE", data)
    )
    (folder / "Read the evidence.html").write_text(page)


if __name__ == "__main__":
    build()
