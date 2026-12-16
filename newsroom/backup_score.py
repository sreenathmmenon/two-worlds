"""Retrospective replay of the translator path with saved readings, without auditor A."""

from check_direction import here, path, read, assess
from fallback import select_reading
import json


def replay():
    gold = read(path / "gold.jsonl")
    first = read(here / "specialist77/direction-specialist.jsonl")
    backup = read(path / "independent.jsonl")
    selected = []
    for r, a, b in zip(gold, first, backup, strict=True):
        assert r["id"] == a["id"] == b["id"]
        # No audit was generated on this benchmark. Only translation validation is scored.
        result = select_reading("", a["output"], "specialist", lambda: b["output"])
        selected.append(
            dict(
                id=r["id"],
                output=result["translation"],
                used_backup="rejected_specialist" in result,
            )
        )
    scored = assess(gold, selected)
    for row, item in zip(scored["rows"], selected, strict=True):
        row["used_backup"] = item["used_backup"]
    scored["totals"]["fallbacks"] = sum(x["used_backup"] for x in selected)
    print(scored["totals"])
    (path / "backup.json").write_text(json.dumps(scored, indent=2) + "\n")


if __name__ == "__main__":
    replay()
