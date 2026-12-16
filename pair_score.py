"""Post-hoc editor replay. Ground truth is used only for scoring."""

import json
from pathlib import Path
from gate import inspect_pair
from score import cohorts, load, valid_proof
from proof import MAYBE, YES, dumps
from collections import Counter


def main():
    sets = cohorts()
    rows = sets["gold"] + sets["sources"]
    a = load("incumbent", "audit", rows)
    b = load("rescue", "translate", rows + sets["bridge"])
    paired = {r["id"]: inspect_pair(a[r["id"]], b[r["id"]]) for r in rows}
    stats = {}
    for name in ["gold", "sources"]:
        counts = Counter()
        for r in sets[name]:
            z = paired[r["id"]]
            truth = r["answer"]["verdict"]
            counts["total"] += 1
            counts["review"] += int(z["review"])
            counts["agreed"] += int(not z["review"])
            counts["valid_facts"] += int(z.get("facts") == r["program"])
            if "decision" not in z:
                continue
            decision = z["decision"]
            counts["correct"] += int(decision["verdict"] == truth)
            counts["wrong_release"] += int(
                not z["review"] and decision["verdict"] == YES and truth != YES
            )
            if truth == MAYBE:
                counts["ambiguous"] += 1
                counts["adaption_proof"] += int(
                    z["proof_source"].startswith("Adaption")
                )
                counts["valid"] += int(valid_proof(decision, r["program"]))
        print(name, dict(counts))
        stats[name] = dict(counts)
    Path("results/paired.json").write_text(dumps(dict(summary=stats, rows=paired)))


if __name__ == "__main__":
    main()
