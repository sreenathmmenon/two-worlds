# Same words, different evidence

**[Explore the 136-question challenge](https://sreenathmenon.com/two-worlds/external.html)** · [Live demo](https://sreenathmenon.com/two-worlds/) · [First responses](distinct.csv) · [After review](review.csv)

**Both systems approved all 63 supported claims. The three-example model approved 11 more that the evidence could not justify. Two Worlds approved zero.** On those 11, the adapter gave ten correct decisions and one invalid response. Its other invalid response was on a different count claim.

| First attempt | Two Worlds | Qwen + 3 examples | Plain Qwen |
| --- | ---: | ---: | ---: |
| All seven fields exact | **134/136** | 115/136 | 47/136 |
| Verdict correct | **134/136** | 121/136 | 74/136 |
| Justified approvals | **63/63** | 63/63 | 33/63 |
| Unsupported approvals | **0/73** | 11/73 | 15/73 |
| Invalid, counted as misses | 2 | **0** | 17 |

The same model with the adapter recovered all 115 exact readings the three-example reader got right, plus 19 others. That is a **14.0 percentage point** gain. It kept all 121 correct verdicts and added 13.

## Replay 534 saved first responses

From the repository root on Python 3.12 or newer, run the following offline. No model download or installation is needed.

```sh
python3 -BS external/replay.py
```

The script uses the released arithmetic checker, verifies the reference programs, rescores the saved outputs and reruns the existing review step. This is a replay of saved answers. It performs no new generation.

## A decision you can inspect

In [June 2025 in Australia](https://www.abs.gov.au/statistics/labour/employment-and-unemployment/labour-force-australia/jun-2025), the employment-to-population ratio displayed 64.2% in both months. Did employment rise? The three-example reader answered a different question about a zero-point change. Two Worlds preserved the count question, so the checker asked for more evidence. The source separately reports 2,000 more employed people. See case `ext-020`.

## What was tested

I built the challenges from public releases. All three readers used Qwen3.5-4B on the same four-bit MLX setup, identical arithmetic checks and greedy decoding with a 160-token limit. The adapter is the released Adaption C checkpoint. No test rate pair occurred in either direction in its 1,069 training examples. Pretraining exposure is unknown.

- **73 distinct UK and Australian point comparisons.** I kept a short published phrase fixed and paired it with matching and deliberately mismatched figures. Two Worlds read both sides of 42/42 pairs exactly. The prompted reader got 36 and the plain reader got 9. The 42 occurrences represent 39 distinct prompt pairs. The UK earlier values are implied by the published rate and quarterly change.
- **50 distinct Eurostat country comparisons.** I wrote claims for the 25 EU members whose displayed annual rates changed. Two Worlds read both sides of 25/25 pairs correctly. The prompted reader got 23 and the plain reader got 8.
- **13 distinct count claims.** I withheld totals and supplied only the displayed rates. All required more evidence. Two Worlds read 11 exactly against zero for both baselines. Two outputs supplied a numerical threshold where a count claim required null. A retrospective [review](review.csv) applied to all 136 responses per reader recovered both, giving **136/136** versus 115 and 47, with no further model calls. This is separate from first-attempt accuracy.

The [148 source-linked cases](cases.csv) include 12 repeated prompts, each mapped to its first answer. [Distinct prompts](distinct.csv) determine the headline score. Some figures and time periods recur. Treat rates as displayed arithmetic inputs. These tests measure specific reading skills and cannot establish a population-wide error rate.

## A second topic and a tie

In a [separately locked follow-up](Inflation.md), the latest annual inflation rate appeared first in 21 full ONS sentences. I wrote one claim per sentence and held it fixed for an earlier-first restatement. Two Worlds and prompted Qwen both scored 21/21 on each format. Plain Qwen got 0 on the original sentences and 6 on the restatements. The [records](inflation.csv) include a link and SHA-256 for each original, with the input sentence identifiable by month and index. The 126 responses here are separate from the 408 in the main study.

## Provenance

[Main protocol](Protocol.md) · [Local lock](labour-seal.txt) · [Original file hashes](labour-frozen.json) · [Exclusions](exclusions.json) · [Inflation lock](inflation-seal.txt) · [Inflation hashes](inflation-frozen.json)

The locks record local files before generation, with no external timestamp. Publisher snapshots are excluded from the repository. A second parser rechecked source figures and wording. It corrected [27 start-date annotations](source-dates.json) in the Eurostat table. The model never saw those dates. Inputs, labels and scores stayed fixed. Four Australian point phrases did not match the displayed arithmetic and were excluded before inference. Rounding can cause this.

Sources include the [Australian Bureau of Statistics](https://www.abs.gov.au/statistics/labour/employment-and-unemployment/labour-force-australia/jun-2025), [UK Office for National Statistics](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/employmentandemployeetypes/bulletins/employmentintheuk/june2025) and [Eurostat](https://ec.europa.eu/eurostat/en/web/products-euro-indicators/w/3-30012026-bp). Each record links to the specific release. UK material contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Australian material is attributed to the Australian Bureau of Statistics under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mismatches are evaluation examples created by the author. The source agencies did not evaluate the model.
