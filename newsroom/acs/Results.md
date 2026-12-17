# Two Worlds on a new publisher

[Explore the latest ten-study review](https://sreenathmenon.com/two-worlds/review.html) · [Methods, source data and reproduction](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

[Explore every answer](https://sreenathmenon.com/two-worlds/#census) · [Pre-run commit](https://github.com/sreenathmmenon/two-worlds/commit/d628847308a76370854b9e5d38e12de06dd66fb7) · [Protocol](Protocol.md) · [459 decisions](decisions.csv) · [Structured scores](summary.json)

**What changed with training?** With a shared arithmetic checker, the adapter recovered all fields in 105 of 153 cases. The same base with examples recovered 21 and the plain base recovered 3. The difference from the prompted model on the primary measure is +54.9 percentage points. The same 4-bit Qwen3.5-4B model read the same evidence and drafts in all three conditions. The weights, primary scoring definition, sampling rule and labels were fixed before inference.

## First responses

| Outcome | Plain | Three examples | Two Worlds |
|---|---:|---:|---:|
| Exact programs / 153 | 3 | 21 | 105 |
| Correct verdicts / 153 | 12 | 73 | 107 |
| Complete jurisdictions / 51 | 0 | 0 | 17 |
| Supported drafts approved / 51 | 8 | 23 | 37 |
| Contradicted or undecidable drafts approved / 102 | 13 | 21 | 0 |
| Invalid responses, all scored as misses | 117 | 18 | 44 |
| Count verdicts / 51 | 0 | 3 | 37 |
| Exact count proofs / 51 | 0 | 2 | 37 |
| Percentage-point verdicts / 51 | 5 | 44 | 20 |
| Relative change verdicts / 51 | 7 | 26 | 50 |

[Base outputs](plain.jsonl) · [Prompted outputs](three.jsonl) · [Specialist outputs](specialist.jsonl) · [Questions](prompts.jsonl) · [Reference fields and answers](gold.jsonl)

C approved 37 drafts, all supported. It missed 14 other supported claims. Thirty of 44 invalid responses occurred on percentage-point drafts. Two usable readings led to wrong decisions and two correct verdicts contained field errors. The relative-change task was strongest at 50/51. An editor should inspect the parsed units and the direction of declines.

**Against three examples.** C gained 34 correct verdicts (+22.2 percentage points). Across 51 jurisdictions it did better in 27, tied in 22 and did worse in 2. Resampling paired triples gave a central 95% range of +15.0 to +30.1 points.

**Against the plain model.** C gained 95 correct verdicts (+62.1 percentage points). Across 51 jurisdictions it did better in 48, tied in 2 and did worse in 1. Resampling paired triples gave a central 95% range of +54.2 to +69.9 points.

**Calculation correction.** The [pre-run lock](pre-run-lock.json) pins the original implementation. Its upper percentile accidentally indexed sorted bootstrap draw 975 instead of 9,750 out of 10,000. Before publishing results I [corrected the single index](../acs_score.py) from 974 to 9749, zero-based. Only the scorer digest changes in the [corrected lock](lock.json). All prompts, labels, raw answers, eligibility checks, primary scores, paired totals, resamples and lower endpoints remain unchanged. The [regression test](../test_external.py) reconstructs the pre-run digest and checks the percentiles.

The intervals describe variation across these groups. Templates repeat, and all data come from one table. The 153 items are not independent reporting events. A count-only shortcut could recognize missing totals in all 51 cases. Exact field recovery tests more than label accuracy. The three labels occur equally often, so a fixed answer gets 51/153. The test uses newly constructed claims, external statistics and overlapping jurisdiction names. It has no newsroom pilot or external human adjudication.

## The source itself

[Appendix Table 2, page 8](https://www2.census.gov/library/publications/2025/demo/acsbr-024.pdf#page=8) gives California’s uninsured shares as 6.4% and 5.9%. Their difference is −0.5 percentage points. The official change is −0.4 because the agency computed it before rounding. Consider 6.37% and 5.93%. Their difference is −0.44 points. All three round to the published values.

In 15 of 51 rows the displayed subtraction and the published change differ. The [rounding check](../acs_rounding.py) constructs an interior example for all 51 rows using integer hundredths of a point, then verifies the three rounding operations. These witnesses illustrate consistency only. They are not estimates of the confidential underlying values. This arithmetic demonstration was added separately and earns no credit in the model scores.

## Reproduction

From the repository root, run `python3 -BS newsroom/acs_score.py` for the primary test or `python3 -BS verify_results.py` for the complete package. Neither command calls a model. To generate fresh answers on Apple Silicon, use an isolated checkout of the pre-run commit, install [the MLX requirements](../requirements-mlx.txt), place the pinned base under `newsroom/models/base` and the released C weights in `newsroom/specialist77`. Run `python3 newsroom/acs_batch.py` there. The generator resumes existing outputs. An empty output directory for predictions is essential for a fresh run. The protocol, source, prompts, labels, configuration and scoring files must stay in place.

## What the shipping workflow would send for review

This comparison was added after observing first-pass misses. It applies the already released one-retry policy and field checks to every system. Unresolved holds count as misses. These are proposed readings before human review. The primary scores above remain unchanged.

| Workflow outcome | Plain | Three examples | Two Worlds |
|---|---:|---:|---:|
| Correct proposals / 153 | 73 | 61 | 147 |
| Exact fields / 153 | 64 | 39 | 143 |
| Cases retried | 117 | 18 | 44 |
| Cases changed or retried | 119 | 35 | 48 |
| Corrected verdicts | 65 | 2 | 41 |
| Newly missed verdicts | 4 | 14 | 1 |
| Holds | 16 | 33 | 6 |
| False approvals | 49 | 21 | 0 |

[Workflow protocol](../acs_review/Protocol.md) · [Complete log](../acs_review/receipts.json) · [Summary](../acs_review/summary.json)
