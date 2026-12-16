# Two Worlds • Paired evaluation

How often does a model handle all three linked claims correctly? Each group has one supported, one contradicted and one unresolved claim. False approvals are unsupported claims accepted. Missed approvals are true claims that did not receive a supported verdict.

## Blind test

| Model | Correct | All three correct | False approvals ↓ | Missed approvals ↓ | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 156/300 (52.0%) | 0/100 (0.0%) | 74/200 (37.0%) | 29/100 (29.0%) | 0/300 (0.0%) |
| Base + 3 examples | 173/300 (57.7%) | 6/100 (6.0%) | 56/200 (28.0%) | 29/100 (29.0%) | 0/300 (0.0%) |
| Two Worlds | 213/300 (71.0%) | 30/100 (30.0%) | 48/200 (24.0%) | 26/100 (26.0%) | 0/300 (0.0%) |

| Change after adaptation | Fixed rows | New errors | Groups gained / lost | Group gain (percentage points) | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Against Base | 69 | 12 | 30 / 0 | +30.00 | +21.00 to +39.00 |
| Against Base + 3 examples | 56 | 16 | 26 / 2 | +24.00 | +15.00 to +33.00 |

| Correct verdicts by subset | Base | Base + 3 examples | Two Worlds |
| --- | ---: | ---: | ---: |
| Counts | 98/180 | 102/180 | 128/180 |
| Units | 37/72 | 46/72 | 57/72 |
| Overlap | 21/48 | 25/48 | 28/48 |
| Separately written prose | 30/60 | 37/60 | 40/60 |
| Supported | 71/100 | 71/100 | 74/100 |
| Contradicted | 1/100 | 10/100 | 45/100 |
| Insufficient | 84/100 | 92/100 | 94/100 |

[Raw logs](results/blind) • [Paired counts and changed IDs](evidence/blind-adapted-comparison.json)

## Development

| Model | Correct | All three correct | False approvals ↓ | Missed approvals ↓ | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Base | 88/180 (48.9%) | 0/60 (0.0%) | 30/120 (25.0%) | 24/60 (40.0%) | 0/180 (0.0%) |
| Base + 3 examples | 100/180 (55.6%) | 3/60 (5.0%) | 29/120 (24.2%) | 22/60 (36.7%) | 0/180 (0.0%) |
| Two Worlds | 116/180 (64.4%) | 11/60 (18.3%) | 21/120 (17.5%) | 28/60 (46.7%) | 0/180 (0.0%) |

| Change after adaptation | Fixed rows | New errors | Groups gained / lost | Group gain (percentage points) | Paired 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Against Base | 43 | 15 | 11 / 0 | +18.33 | +8.33 to +28.33 |
| Against Base + 3 examples | 34 | 18 | 9 / 1 | +13.33 | +3.33 to +23.33 |

| Correct verdicts by subset | Base | Base + 3 examples | Two Worlds |
| --- | ---: | ---: | ---: |
| Counts | 52/108 | 56/108 | 69/108 |
| Units | 19/36 | 24/36 | 28/36 |
| Overlap | 17/36 | 20/36 | 19/36 |
| Supported | 36/60 | 38/60 | 32/60 |
| Contradicted | 1/60 | 5/60 | 31/60 |
| Insufficient | 51/60 | 57/60 | 53/60 |

[Raw logs](results/dev) • [Paired counts and changed IDs](evidence/dev-adapted-comparison.json)

## Interpretation

The primary measure counts complete triples. Each interval resamples paired source groups 10,000 times. If it includes zero, the evidence for a difference in complete-group performance is inconclusive. The individual row rates are descriptive. The different subsets overlap.

All three systems use the same pinned Qwen3.5-4B text backbone, greedy decoding with thinking disabled, a 12-token limit and identical within-split batch sizes. Only the prompted base receives the three training demonstrations. The adapter is checked against the original exported weights. No answer keys or verifier-generated corrections enter the predictions.

These are short-label tests on synthetic English claims with exact figures. The corrections and hypothetical proof examples in the offline inspector are verified references. A model verdict alone does not establish that the model can generate valid proofs.

Adaption’s separate on-dataset preference chart favored the base 54% to 46%. The 9.3/10 data score measures the enhanced dataset. The model trained using the original fields. See [training evidence](RUN.md).

## Detailed answers on 30 matched groups

We selected 18 count, 7 unit and 5 survey groups by hash before local scoring. The same 90 prompts were issued to all three systems. The stricter task asks for a five-field JSON response, with two possible scenarios whenever information is insufficient.

| Model | Strict format | Correct verdict in format | All three correct | Valid opposite worlds |
| --- | ---: | ---: | ---: | ---: |
| Base | 37/90 | 27/90 | 0/30 | 2/30 |
| Base + 3 examples | 82/90 | 75/90 | 20/30 | 6/30 |
| Two Worlds | 90/90 | 85/90 | 26/30 | 18/30 |

Opposite worlds are scored over all 30 unresolved items, including malformed and missing responses. The checker enforces the given totals, exact rates, nonnegative integers, survey marginals, a nonempty missing fact and true-first, false-second order. It does not certify the quality of free-text explanations or corrections.

## What changed for an editor

The largest gain came from recognizing contradictions. Of the 100 contradicted drafts on the blind test, Two Worlds rejected 45 and incorrectly approved 44. It withheld judgment on 11. The prompted control rejected 10 and approved 49. The change matters, but these results support keeping an editor in the loop.

On the separate detailed test, counting one explicit verdict field even when the surrounding response violated the JSON contract yielded 51 correct for the base, 75 for the three-example base and 85 for Two Worlds. This exploratory check suggests formatting explains part of the gap to the plain model. It does not explain the gain over the prompted control.

**Where the proofs failed.** The adapter identified all 30 unresolved cases as unresolved. Eighteen answers supplied valid opposing worlds. Among the 12 failures, six violated the supplied rates, five produced two examples with the same conclusion, and one presented valid scenarios in reverse order. For instance, in holdout-counts-007, 43 of 100 versus 91 of 100 and 86 of 200 versus 91 of 100 both show an increase. Neither disproves the draft. The reference verifier catches that even when the verdict is right.

**Recommendation.** Lead the demo with the detailed audit, showing the actual response alongside the independent check. Withhold any failed proof and ask for missing information. Score repaired outputs separately if a later version generates a corrected pair. The primary result remains 213/300 on the full blind label test. The 85/90 detailed verdict result is for the smaller sample only.

[Inspect the blind responses](<Two Worlds - Blind results.html>) • [Scoring details](evidence/audit-comparison.json)