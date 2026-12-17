# Two Worlds | How the reviewer checks a headline

[Inspect every decision](review.html) · [Scores](newsroom/precision/final-summary.json) · [Per-case receipts](newsroom/precision/final-receipts.json)

**Start with Kentucky.** The uninsured share went from 5.4% to 6.8%. A draft says it rose by more than 0.7 percentage points. The first translation repeats fields and initially uses equality. The reviewer finds the complete seven-field prefix, checks the two displayed rates, and reads “more than” as a strict lower bound. The difference is 1.4 points, so the draft passes. A claim about how many residents were uninsured would still require population totals.

## What the results mean

The same Adaption C LoRA produced every specialist translation. There was no new training. The review rules see the generated text, evidence and claim, with one optional retry. They cannot access the reference answers. The tables distinguish first responses from reviewed results. Each reviewer uses the same first output and can request the same extra output on a schema failure. A retry counts when the reviewer calls for it. All retry-bank generations are retained, including unused ones. No latency claim follows from these call counts.

A correct verdict can hide a wrong extraction. Exact requires every field. A hold counts as a miss. A false approval supports a claim whose reference says contradicted or insufficient. Every proposed decision requires human review.

## Percentage-point claims only

| Study and reader | n | First correct | Prior review | New review | New exact | False approvals | Retries, prior → new |
|---|---:|---:|---:|---:|---:|---:|---:|
| Electricity | 36 | 17 | 19 | 36 | 36 | 0 | 17 → 2 |
| Boundary | 36 | 18 | 33 | 36 | 36 | 0 | 15 → 1 |
| Census | 51 | 20 | 51 | 51 | 51 | 0 | 30 → 0 |
| Signed comparisons | 60 | 13 | 54 | 60 | 60 | 0 | 43 → 9 |

## New source, frozen before generation

| Study and reader | n | First correct | Prior review | New review | New exact | False approvals | Retries, prior → new |
|---|---:|---:|---:|---:|---:|---:|---:|
| Specialist | 48 | 25 | 21 | 48 | 48 | 0 | 17 → 2 |
| Three examples | 48 | 35 | 13 | 40 | 39 | 0 | 1 → 1 |
| Plain base | 48 | 25 | 16 | 39 | 36 | 1 | 14 → 14 |

[Our World in Data](https://ourworldindata.org/grapher/share-of-electricity-production-from-renewable-sources) provides the 2016 and 2023 electricity shares. We wrote the claims. The [sampling protocol](newsroom/precision/energy/Protocol.md) balances rises and falls in 48 geographies across four layouts. Each has one question. The reviewer recovered 17 additional point verdicts and ten relative verdicts the prior path held. The point difference was 47.2 percentage points. This is a test of constructed wording on a new data source. It cannot establish general newsroom accuracy.

We rounded the source figures to one decimal and tested arithmetic on the displayed values. Allowing each figure to vary independently by ±0.05 points places **38 of 48** near enough to a boundary that the verdict could change. The interactive viewer labels those cases. Ask for unrounded inputs before publication. [Source credit and processing](newsroom/precision/energy/metadata.json)

## New synthetic challenge

| Study and reader | n | First correct | Prior review | New review | New exact | False approvals | Retries, prior → new |
|---|---:|---:|---:|---:|---:|---:|---:|
| Specialist | 60 | 34 | 55 | 60 | 60 | 0 | 18 → 1 |
| Three examples | 60 | 32 | 29 | 41 | 36 | 2 | 10 → 10 |
| Plain base | 60 | 25 | 29 | 37 | 34 | 11 | 24 → 24 |

[Boundary 60](newsroom/precision/fresh/Protocol.md) was locked with the first version of the repair rules. That version got 60 correct with 15 retries. The later prefix and date version replayed those generations, retaining all 60 with one retry. The final year-specific count check changes neither new study. Both include small sets of repeated sentence patterns.

## Census development replay

| Study and reader | n | First correct | Prior review | New review | New exact | False approvals | Retries, prior → new |
|---|---:|---:|---:|---:|---:|---:|---:|
| Specialist | 153 | 107 | 147 | 153 | 153 | 0 | 44 → 0 |
| Three examples | 153 | 73 | 61 | 71 | 58 | 21 | 18 → 18 |
| Plain base | 153 | 12 | 73 | 80 | 71 | 48 | 117 → 117 |

The original 44 invalid generations remain available in the viewer. A validated seven-field prefix resolved 30 repeated-field point outputs. Grounding resolved 14 count outputs with a numeric threshold or unexplained totals. The candidate calls for no further generations here. **Previous assisted percentage-point accuracy was already 51/51.** The six additional correct verdicts come from five counts and one relative comparison. The prior reviewer used 44 retries and found 143 exact programs. A whole-prompt replacement dropped invalids to ten but lost 22 previously correct verdicts and added a false approval. We rejected it.

## Other historical replays

| Study and reader | n | First correct | Prior review | New review | New exact | False approvals | Retries, prior → new |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original questions | 204 | 200 | 156 | 204 | 204 | 0 | 4 → 4 |
| Signed comparisons | 120 | 50 | 106 | 120 | 120 | 0 | 48 → 14 |
| Switch | 36 | 33 | 36 | 36 | 36 | 0 | 3 → 3 |
| Forward | 51 | 42 | 51 | 51 | 51 | 0 | 9 → 0 |
| Union rates | 51 | 39 | 48 | 51 | 51 | 0 | 12 → 10 |
| Transfer | 84 | 80 | 30 | 84 | 84 | 0 | 1 → 1 |
| Counts | 100 | 100 | 84 | 100 | 100 | 0 | 0 → 0 |

These are paired replays of the standalone reviewer on stored first responses. Comparisons for union rates and transfer include 13 newly generated fallback responses shared by both paths. Applying the prior standalone reviewer to a table or a newest-first passage can produce a hold even when the original model got the right verdict. The gains on these rows measure that repair. Study sets share formats, sources and sometimes pairs. Keep their scores separate.

## Audit and reproduce

From the extracted directory with Python 3.12 or later, run `python3 -BS verify_precision.py`. This replays the original manifest and score checks, regenerates the new references, validates the local protocol hashes and checks the recorded decisions per example. It requires no model or network access. See the [project guide](README.md) for inference instructions and the [review lab](review.html) for all decisions.

The first review is in `precision_review.py`, the prefix and ordering layer in `precision_reader.py`, and the explicit year count comparison in `precision_final.py`, all under `newsroom/`. The last change followed inspection of the two older union cases. The independent verifier checks that the only changed records since the electricity freeze are in that older study. Local hashes support reproduction and do not provide an external timestamp. Guardrails cover a narrow English grammar. They cannot verify that a subject actually refers to the same population, that a rate was measured well, or that a causal interpretation is justified.

## Additional safeguard in the local reader

After the comparison, we found a unit error on the plain base. Its table reading used points for a relative claim. The locked results shown above retain that false approval. The local entry point now preserves the original hold on such conflicts. Applied to the saved outputs, this holds four control responses that the prior reviewer also held. One was a false approval and three had the correct verdict for the wrong reason. All 907 trained specialist records remain identical. The full comparison and this post-study guard can be checked separately with `python3 -BS newsroom/precision_safe_check.py`.
