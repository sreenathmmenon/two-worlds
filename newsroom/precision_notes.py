"""Generate a judge-facing summary from paired receipts."""

from pathlib import Path
import json
from precision_dashboard import rounding

here = Path(__file__).resolve().parent
d = here / "precision"
stats = json.loads((d / "final-summary.json").read_bytes())
cases = json.loads((d / "final-receipts.json").read_bytes())


def table(keys):
    lines = [
        "| Study and reader | n | First correct | Prior review | New review | New exact | False approvals | Retries, prior → new |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, key in keys:
        dataset, _, family = key.partition("/")
        s = stats[dataset][family or "all"]
        a, b, c = [s[t] for t in ("raw", "released", "candidate")]
        lines.append(
            f"| {name} | {a['n']} | {a['correct']} | {b['correct']} | {c['correct']} | {c['exact']} | {c['false_approval']} | {b['retries']} → {c['retries']} |"
        )
    return "\n".join(lines)


readers = [
    ("Specialist", "specialist"),
    ("Three examples", "three"),
    ("Plain base", "plain"),
]


def group(prefix):
    return table([(label, prefix + "-" + tag) for label, tag in readers])


p = stats["energy-specialist"]["points"]
n = sum(rounding(r["reference"])["sensitive"] for r in cases["energy-specialist"])
text = f"""# Two Worlds | How the reviewer checks a headline

[Inspect every decision](review.html) · [Scores](newsroom/precision/final-summary.json) · [Per-case receipts](newsroom/precision/final-receipts.json)

**Start with Kentucky.** The uninsured share went from 5.4% to 6.8%. A draft says it rose by more than 0.7 percentage points. The first translation repeats fields and initially uses equality. The reviewer finds the complete seven-field prefix, checks the two displayed rates, and reads “more than” as a strict lower bound. The difference is 1.4 points, so the draft passes. A claim about how many residents were uninsured would still require population totals.

## What the results mean

The same Adaption C LoRA produced every specialist translation. There was no new training. The review rules see the generated text, evidence and claim, with one optional retry. They cannot access the reference answers. The tables distinguish first responses from reviewed results. Each reviewer uses the same first output and can request the same extra output on a schema failure. A retry counts when the reviewer calls for it. All retry-bank generations are retained, including unused ones. No latency claim follows from these call counts.

A correct verdict can hide a wrong extraction. Exact requires every field. A hold counts as a miss. A false approval supports a claim whose reference says contradicted or insufficient. Every proposed decision requires human review.

## Percentage-point claims only

{table([("Electricity", "energy-specialist/points"), ("Boundary", "fresh-specialist/points"), ("Census", "acs-specialist/points"), ("Signed comparisons", "direction120-specialist/points")])}

## New source, frozen before generation

{group("energy")}

[Our World in Data](https://ourworldindata.org/grapher/share-of-electricity-production-from-renewable-sources) provides the 2016 and 2023 electricity shares. We wrote the claims. The [sampling protocol](newsroom/precision/energy/Protocol.md) balances rises and falls in 48 geographies across four layouts. Each has one question. The reviewer recovered 17 additional point verdicts and ten relative verdicts the prior path held. The point difference was {100 * (p["candidate"]["correct"] - p["released"]["correct"]) / p["candidate"]["n"]:.1f} percentage points. This is a test of constructed wording on a new data source. It cannot establish general newsroom accuracy.

We rounded the source figures to one decimal and tested arithmetic on the displayed values. Allowing each figure to vary independently by ±0.05 points places **{n} of 48** near enough to a boundary that the verdict could change. The interactive viewer labels those cases. Ask for unrounded inputs before publication. [Source credit and processing](newsroom/precision/energy/metadata.json)

## New synthetic challenge

{group("fresh")}

[Boundary 60](newsroom/precision/fresh/Protocol.md) was locked with the first version of the repair rules. That version got 60 correct with 15 retries. The later prefix and date version replayed those generations, retaining all 60 with one retry. The final year-specific count check changes neither new study. Both include small sets of repeated sentence patterns.

## Census development replay

{group("acs")}

The original 44 invalid generations remain available in the viewer. A validated seven-field prefix resolved 30 repeated-field point outputs. Grounding resolved 14 count outputs with a numeric threshold or unexplained totals. The candidate calls for no further generations here. **Previous assisted percentage-point accuracy was already 51/51.** The six additional correct verdicts come from five counts and one relative comparison. The prior reviewer used 44 retries and found 143 exact programs. A whole-prompt replacement dropped invalids to ten but lost 22 previously correct verdicts and added a false approval. We rejected it.

## Other historical replays

{table([(label, name + "-specialist") for label, name in [("Original questions", "data"), ("Signed comparisons", "direction120"), ("Switch", "switch36"), ("Forward", "forward51"), ("Union rates", "bls51"), ("Transfer", "transfer84"), ("Counts", "counts100")]])}

These are paired replays of the standalone reviewer on stored first responses. Comparisons for union rates and transfer include 13 newly generated fallback responses shared by both paths. Applying the prior standalone reviewer to a table or a newest-first passage can produce a hold even when the original model got the right verdict. The gains on these rows measure that repair. Study sets share formats, sources and sometimes pairs. Keep their scores separate.

## Audit and reproduce

From the extracted directory with Python 3.12 or later, run `python3 -BS verify_precision.py`. This replays the original manifest and score checks, regenerates the new references, validates the local protocol hashes and checks the recorded decisions per example. It requires no model or network access. See the [project guide](README.md) for inference instructions and the [review lab](review.html) for all decisions.

The first review is in `precision_review.py`, the prefix and ordering layer in `precision_reader.py`, and the explicit year count comparison in `precision_final.py`, all under `newsroom/`. The last change followed inspection of the two older union cases. The independent verifier checks that the only changed records since the electricity freeze are in that older study. Local hashes support reproduction and do not provide an external timestamp. Guardrails cover a narrow English grammar. They cannot verify that a subject actually refers to the same population, that a rate was measured well, or that a causal interpretation is justified.
"""
(here.parent / "Review.md").write_text(text)
with (here.parent/'Review.md').open('a') as f:
    f.write("""
## Additional safeguard in the local reader

After the comparison, we found a unit error on the plain base. Its table reading used points for a relative claim. The locked results shown above retain that false approval. The local entry point now preserves the original hold on such conflicts. Applied to the saved outputs, this holds four control responses that the prior reviewer also held. One was a false approval and three had the correct verdict for the wrong reason. All 907 trained specialist records remain identical. The full comparison and this post-study guard can be checked separately with `python3 -BS newsroom/precision_safe_check.py`.
""")
