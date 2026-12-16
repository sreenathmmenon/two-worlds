# Field 500 · evidence for the editor

[Inspect every decision](<Read the evidence.html>) · [Protocol](Protocol.md) · [Inputs](prompts.jsonl) · [Sources](sources.jsonl) · [Raw runs](tw2-Field500.zip) · [Full metrics](summary.json)

## Direct labels

| Model | Correct / 500 | Complete / 100 | False approvals / 300 | Missed approvals / 200 | Ambiguities found / 100 | Invalid | Exact programs / 500 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base 4B | 272 | 0 | 197 | 17 | 79 | 0 | — |
| 4B with three examples | 297 | 1 | 179 | 22 | 93 | 0 | — |
| Base 9B | 286 | 0 | 203 | 6 | 71 | 0 | — |
| Adaption A | 317 | 2 | 121 | 62 | 100 | 0 | — |

Excluding one 96% and 99% pair seen in older evaluation material, Adaption A got 315/495 claims and 2/99 groups right. Neither training dataset included that pair.

## Interpretation with a shared arithmetic checker

| Model | Correct / 500 | Complete / 100 | False approvals / 300 | Missed approvals / 200 | Ambiguities found / 100 | Invalid | Exact programs / 500 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base 4B | 89 | 0 | 46 | 158 | 1 | 310 | 86 |
| 4B with three examples | 307 | 3 | 80 | 66 | 5 | 22 | 171 |
| Base 9B | 84 | 0 | 13 | 150 | 1 | 402 | 71 |
| Independent B | 400 | 72 | 50 | 50 | 100 | 0 | 399 |

Excluding one 96% and 99% pair seen in older evaluation material, Independent B got 395/495 claims and 71/99 groups right. Neither training dataset included that pair.

## What broke

A larger decrease has a more negative signed value. In all 100 incorrect decisions from the companion, the translated program used the wrong comparison on a decline. One further case swapped the two rates and still produced the expected uncertainty label. The exact-field score catches that mistake.

After inspecting those errors, I implemented a comparator check for explicitly stated magnitudes. Its inputs are the model program and the claim. The rule has no access to the source table or reference answer. The following replay is diagnostic and was designed after seeing the errors.

| Model | Original correct | With comparison check | Fixed | Regressions | False approvals after check |
|---|---:|---:|---:|---:|---:|
| Base 4B | 89 | 183 | 94 | 0 | 1 |
| 4B with three examples | 307 | 344 | 37 | 0 | 65 |
| Base 9B | 84 | 85 | 1 | 0 | 12 |
| Independent B | 400 | 500 | 100 | 0 | 0 |

## Direction 120 · fresh wording and rates

I locked the comparison rule and then tested it on 120 further pairs. Each supplies one signed-change question, with 60 increases and 60 decreases. The language includes “over”, “under”, “at least”, “at most” and “exactly”. This is a targeted arithmetic test with related templates. It uses local 4-bit inference, so it is separate from the L4 results above.

The base went from 38 to 56 correct. The companion went from 98 to 114 with 16 fixes, zero regressions and six false approvals. It exactly recovered 108 programs after correction. A subsequent sign-conflict check withheld 12 of these 120 decisions on replay, including six otherwise correct ones and all six errors. This last abstention rule was designed after review. Do not treat it as a new blind result. [Read the per-case differences](../direction120/summary.json).

## Scope

The World Bank supplies the published indicator values. All headlines and the ten-domain sample were constructed for this project. We treat rates rounded to one decimal as exact for these exercises. The same 100 source pairs support both comparisons. These tests do not assess source truth, natural newsroom prevalence or official contest standings. [Method and attribution](../Review.md).
