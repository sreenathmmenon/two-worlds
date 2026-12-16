"""Build an inspectable paired run summary and label-by-label error breakdown."""

import json
from pathlib import Path

from twoworlds.score import load_predictions, parse, score
from twoworlds.seal import read
from twoworlds.verify import require


def value(m):
    return f"{m['count']}/{m['total']} ({m['percent']:.1f}%)"


def summarize(split):
    doc = json.loads(Path(f"evidence/{split}-adapted-comparison.json").read_text())
    source = read(f"data/{split}/records.jsonl")
    exp = {
        k: load_predictions(Path("results", split, k + "-short.jsonl"), source)
        for k in doc["cases"]
    }
    models = {"plain": "Base", "three": "Base + 3 examples", "adapted": "Two Worlds"}
    lines = [
        "## " + ("Blind test" if split == "blind" else "Development"),
        "",
        "| Model | Correct | All three correct | False approvals ↓ | Missed approvals ↓ | Invalid |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for k, metrics in doc["cases"].items():
        lines.append(
            "| "
            + models[k]
            + " | "
            + " | ".join(
                value(metrics[field])
                for field in [
                    "accuracy",
                    "complete_groups",
                    "false_approvals",
                    "missed_approvals",
                    "invalid_or_missing",
                ]
            )
            + " |"
        )
    lines += [
        "",
        "| Change after adaptation | Fixed rows | New errors | Groups gained / lost | Group gain (percentage points) | Paired 95% interval |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for k, m in doc["versus"].items():
        lo, hi = m["bootstrap_95_points"]
        lines.append(
            f"| Against {models[k]} | {len(m['fixed'])} | {len(m['regressed'])} | {m['gained']} / {m['lost']} | {m['gain_points']:+.2f} | {lo:+.2f} to {hi:+.2f} |"
        )
    lines += [
        "",
        "| Correct verdicts by subset | Base | Base + 3 examples | Two Worlds |",
        "| --- | ---: | ---: | ---: |",
    ]
    subsets = [
        (family.title(), [r for r in source if r["family"] == family])
        for family in ["counts", "units", "overlap"]
    ]
    if split == "blind":
        subsets.append(
            (
                "Separately written prose",
                [r for r in source if r["group"].startswith("prose-")],
            )
        )
    for label in ["SUPPORTED", "CONTRADICTED", "INSUFFICIENT"]:
        subsets.append(
            (label.title(), [r for r in source if r["target"]["verdict"] == label])
        )
    for desc, rows in subsets:
        lines.append(
            "| "
            + desc
            + " | "
            + " | ".join(
                str(
                    sum(
                        parse(out[r["id"]], "short")[0] == r["target"]["verdict"]
                        for r in rows
                    )
                )
                + "/"
                + str(len(rows))
                for out in exp.values()
            )
            + " |"
        )
    if split == "blind":
        for k in models:
            require(
                doc["prose"][k]["accuracy"]
                == score(subsets[3][1], exp[k], "short")[0]["accuracy"],
                "prose tally",
            )
    lines += [
        "",
        f"[Raw logs](results/{split}) • [Paired counts and changed IDs](evidence/{split}-adapted-comparison.json)",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    parts = [
        "# Two Worlds • Paired evaluation",
        "",
        "How often does a model handle all three linked claims correctly? Each group has one supported, one contradicted and one unresolved claim. False approvals are unsupported claims accepted. Missed approvals are true claims that did not receive a supported verdict.",
        "",
    ]
    for s in ["blind", "dev"]:
        if Path(f"evidence/{s}-adapted-comparison.json").exists():
            parts.append(summarize(s))
    parts += [
        "## Interpretation",
        "",
        "The primary measure counts complete triples. Each interval resamples paired source groups 10,000 times. If it includes zero, the evidence for a difference in complete-group performance is inconclusive. The individual row rates are descriptive. The different subsets overlap.",
        "",
        "All three systems use the same pinned Qwen3.5-4B text backbone, greedy decoding with thinking disabled, a 12-token limit and identical within-split batch sizes. Only the prompted base receives the three training demonstrations. The adapter is checked against the original exported weights. No answer keys or verifier-generated corrections enter the predictions.",
        "",
        "These are short-label tests on synthetic English claims with exact figures. The corrections and hypothetical proof examples in the offline inspector are verified references. A model verdict alone does not establish that the model can generate valid proofs.",
        "",
        "Adaption’s separate on-dataset preference chart favored the base 54% to 46%. The 9.3/10 data score measures the enhanced dataset. The model trained using the original fields. See [training evidence](RUN.md).",
    ]
    Path("Evaluation.md").write_text("\n".join(parts) + "\n")
