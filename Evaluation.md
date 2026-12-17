# Two Worlds · What an editor can verify

[Explore the latest ten-study review](https://sreenathmenon.com/two-worlds/review.html) · [Methods, source data and reproduction](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

For the current release, see the [new Census study](newsroom/acs/Results.md), [specialist results](README.md) and [scorecard](scorecard.json). The comparisons below describe the earlier auditor and independent adapter.

**The Adaption model solved 30 of 100 blind groups. The strongest prompt baseline solved six.** Each group needs three correct answers, including a draft that should be accepted, one that should be rejected and one that needs more information. A second, separately trained Colab system then tackled the harder problem of proving why the information was insufficient.

[Open the claim browser](<Two Worlds.html>) · [Data notes](Data.md) · [Evaluation protocol](Protocol.md) · [Raw predictions](results/)

## 1. Adaption entry

On the original 300 blind label questions, Adaption A corrected 56 mistakes made by the three-example baseline and introduced 16 new errors. It gained 26 complete groups and lost two. The net change was **24 percentage points**, with a paired 95% bootstrap interval of 15 to 33 points, resampling 100 underlying sources 10,000 times. The same comparison against the plain base gained 30 points, with an interval of 21 to 39.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 156/300 | 0/100 | 74/200 | 29/100 | 0 | — | — |
| Base + three examples | 173/300 | 6/100 | 56/200 | 29/100 | 0 | — | — |
| Adaption A | 213/300 | 30/100 | 48/200 | 26/100 | 0 | — | — |

On the 60 separately written synthetic questions within this study, A got 40 right against 30 and 37. Adaption’s own on-dataset preference chart favored the base 54% to 46%. Human-style preference and exact correctness measure different outcomes. The training log’s data-quality increase of 5.0 to 9.3 concerns rewritten data. We kept original fields after inspecting changes in the target decisions.

### Could the model defend its verdict?

The [sample](prior/evidence/audit-selection.json) selected 30 whole groups by hash, before local scoring. These 90 items overlap the 300 above. A valid proof needs a nonblank request and two feasible examples, the first making the draft true and the second false. Every known total, percentage and survey margin must be preserved. The validator does not grade the quality of the prose.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 27/90 | 0/30 | 0/60 | 30/30 | 53 | 2/30 | — |
| Base + three examples | 75/90 | 20/30 | 2/60 | 7/30 | 8 | 6/30 | — |
| Adaption A | 85/90 | 26/30 | 2/60 | 3/30 | 0 | 18/30 | — |

On 12 failed proofs, six violated the rates, five gave the same outcome twice and one reversed the order. This led directly to a design change. Give the model the language task of extracting the claim, then independently construct and check the arithmetic.

## 2. Fresh experiment

The second [protocol](Protocol.md) locked 60 groups of three plus 12 zero-rate pairs. The 204 prompts contain 144 count claims, 36 set intersections, 12 point changes and 12 relative changes. No numerical signature matched either training set. The two training sets themselves share 59 signatures. These are synthetic English questions drawn from a limited set of constructions.

**Training provenance.** The second Adaption workflow produced no downloadable model after six attempts, covering two instruction variants and 4B and 2B configurations. The table row called Colab adapter is the independent fallback trained on the original 2,520 examples, with a smaller LoRA rank. It is not an AutoScientist result. The protocol's intended second platform model is absent. Its planned comparison is presented as a follow-up using the Colab weights.

### Direct label, no checker

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 102/204 | 0/60 | 37/132 | 28/72 | 0 | — | — |
| Base + three examples | 116/204 | 10/60 | 25/132 | 37/72 | 0 | — | — |
| Adaption A | 146/204 | 20/60 | 24/132 | 22/72 | 0 | — | — |
| Colab adapter | 155/204 | 33/60 | 12/132 | 28/72 | 0 | — | — |

On a new set in the original label format, A corrected 38 of the three-example model’s errors and introduced 8 new ones. All three original conditions ran on T4. The separate Colab adapter ran on L4.

### Direct JSON audit, no checker

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 56/204 | 0/60 | 0/132 | 70/72 | 99 | 0/60 | — |
| Base + three examples | 179/204 | 49/60 | 1/132 | 11/72 | 13 | 0/60 | — |
| Adaption A | 167/204 | 49/60 | 6/132 | 12/72 | 0 | 12/60 | — |
| Colab adapter | 187/204 | 58/60 | 1/132 | 9/72 | 0 | 19/60 | — |

A supplied 12 valid opposing proofs, out of 60 needed. In this mode every model writes its own reasoning and witnesses. Malformed replies fail under the frozen parser. The measurements include instruction-following and formatting.

### Model translation with the same exact checker

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 33/204 | 1/60 | 9/132 | 58/72 | 146 | 3/60 | 12/204 |
| Base + three examples | 73/204 | 10/60 | 24/132 | 40/72 | 83 | 13/60 | 53/204 |
| Adaption A | 0/204 | 0/60 | 0/132 | 72/72 | 204 | 0/60 | 0/204 |
| Colab adapter | 204/204 | 60/60 | 0/132 | 0/72 | 0 | 60/60 | 204/204 |

The checker sees the translation alone. It cannot fetch a gold answer, the original text or a group ID. All 204 Colab translations matched the typed references, including operators, signs and null totals. All 60 ambiguous cases had valid opposing examples. A was trained to answer directly and returned incompatible responses on every prompt in this new format. Its zero is a format failure. The plain and prompted baselines also produced many malformed responses. The measured gains include the ability to express the task in the requested schema.

The Colab system gained 83.33 percentage points on complete triples over the three-example baseline with the same checker. A paired 95% interval over groups is 73.33 to 91.67 points. The sample shares templates and generation rules with the training task. No estimate here warrants automatic publication.

### Hardware-matched translation replay

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 32/204 | 1/60 | 11/132 | 58/72 | 144 | 3/60 | 12/204 |
| Base + three examples | 73/204 | 10/60 | 25/132 | 40/72 | 82 | 13/60 | 54/204 |
| Colab adapter | 204/204 | 60/60 | 0/132 | 0/72 | 0 | 60/60 | 204/204 |

The replay runs the same prompts with the companion adapter enabled or disabled on one L4. The base changed by one answer across runs. This replay adds no independent evidence groups.

## 3. Transfer and robustness

**Reported percentages.** Each of 12 rate pairs from the ONS and Pew supports three constructed questions with totals hidden. For these questions the unit being asked about predicts the label, so a high verdict score alone could be misleading. Exact field matches test more than label choice. This is a reasoning exercise on displayed values.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 4/36 | 0/12 | 6/24 | 12/12 | 25 | 0/12 | 3/36 |
| Base + three examples | 22/36 | 0/12 | 5/24 | 2/12 | 1 | 0/12 | 20/36 |
| Colab adapter | 36/36 | 12/12 | 0/24 | 0/12 | 0 | 12/12 | 36/36 |

**Separately written editorial stress test.** Twelve additional groups cover unfamiliar prose about counts and set intersections. Written after the first Colab scores were available, these are exploratory checks.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 4/36 | 0/12 | 0/24 | 12/12 | 30 | 0/12 | 0/36 |
| Base + three examples | 14/36 | 4/12 | 4/24 | 8/12 | 15 | 4/12 | 13/36 |
| Colab adapter | 36/36 | 12/12 | 0/24 | 0/12 | 0 | 12/12 | 36/36 |

## 4. Direct public comparison

We ran [Numeric Fact-Checker v3](https://huggingface.co/Padmini1/adaption_numeric_fact_checker_v3_augm) on its own Qwen3-4B-Base with its native table, question and claimed answer. It received no examples, no system prompt, greedy decoding and up to 400 output tokens. We required one explicit verdict line. Two Worlds received the same numeric statements as direct label questions, including the option to say insufficient. All 48 are answerable. Twelve pairs reuse the source rates, twelve use constructed business rates. The base models, output formats and generation budgets differ. These are project-created comparisons, not an official evaluation.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 21/48 | 0/24 | 24/24 | 3/24 | 0 | — | — |
| Base + three examples | 24/48 | 0/24 | 24/24 | 0/24 | 0 | — | — |
| Adaption A | 21/48 | 0/24 | 15/24 | 12/24 | 0 | — | — |
| Colab adapter | 27/48 | 3/24 | 20/24 | 1/24 | 0 | — | — |
| Numeric Fact-Checker v3 | 38/48 | 14/24 | 0/24 | 10/24 | 0 | — | — |

The public model gave 38/48 correct verdicts with 0 unparseable responses. Its [optional calculator](https://github.com/Padmini-Matam/numeric-fact-checker) was outside this direct comparison. The raw comparison favors Numeric Fact-Checker v3 over either Two Worlds adapter in label-only mode.

### Exploratory direct audits

After observing the direct label results, we ran a [supplemental test](Supplement.md) giving all four Qwen3.5 conditions their existing 320-token audit format to allow an explanation before choosing a verdict. No arithmetic tool was available. These are the same 48 cases. The last row repeats the original public result as a reference.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 4/48 | 0/24 | 6/24 | 20/24 | 37 | — | — |
| Base + three examples | 48/48 | 24/24 | 0/24 | 0/24 | 0 | — | — |
| Adaption A | 41/48 | 17/24 | 5/24 | 2/24 | 0 | — | — |
| Colab adapter | 48/48 | 24/24 | 0/24 | 0/24 | 0 | — | — |
| Numeric Fact-Checker v3 | 38/48 | 14/24 | 0/24 | 10/24 | 0 | — | — |

### Translations with a checker

The Colab system and three-example base tie at 48/48 with the same Two Worlds checker. This subset therefore supplies no evidence of an advantage from training in this mode. The comparator's calculator-assisted system was not evaluated.

| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 16/48 | 4/24 | 7/24 | 14/24 | 24 | — | 12/48 |
| Base + three examples | 48/48 | 24/24 | 0/24 | 0/24 | 0 | — | 48/48 |
| Colab adapter | 48/48 | 24/24 | 0/24 | 0/24 | 0 | — | 48/48 |

[Every answerable claim side by side](results/side-by-side.csv) · [Group and row changes](results/paired-diagnostics.json) · [Results by claim type](results/by-family.csv)

## 5. How the two models work together

This is an exploratory product workflow designed after scoring. It does not change either model’s score. Adaption proposes a verdict and examples. The companion model independently extracts the facts. The exact checker rejects infeasible scenarios, replaces failed proofs and flags disagreement for review. On the 204 cases, 133 cases passed the agreement check and 71 were flagged for review due to disagreement or a malformed or infeasible audit. Of 60 ambiguous claims, 12 used verified Adaption scenarios and 48 used witnesses from the checker. All 60 final proofs passed the arithmetic validator. Review flags are visible in [the recorded replay](results/paired.json). Agreement cannot catch a shared misunderstanding.

### A disagreement worth seeing

In a separate six-example T4 reload test, both adapters read the same census excerpt. The Adaption model correctly calculated a change from 64.3% to 62.5% as a 1.8-point decline and about a 2.8% relative decline. It nevertheless approved the proposed 1.8% relative decline. The companion extracted a relative comparison against −1.8. Exact arithmetic contradicted that claim and the review screen flagged the disagreement. The displayed rates are treated as exact for this exercise. These six examples demonstrate behavior and are excluded from the benchmark totals. [See all six saved runs](reference/tw2-Live.json).

**Read the columns.** False approvals count unsupported drafts approved. Missed approvals count supported drafts without an approval. Invalid responses are included among errors. Complete groups require every verdict correct. Pairs are used only for the 48-question comparison. The 24 zero-rate cases affect row-level results only. Exact facts require equality of every typed field. No secondary interval is adjusted for multiple comparisons.
