---
license: apache-2.0
base_model: Qwen/Qwen3.5-4B
library_name: peft
pipeline_tag: text-generation
language:
  - en
tags:
  - numerical-reasoning
  - lora
  - fact-checking
---
# Two Worlds · Evidence for a headline

**The US union membership rate fell from 10.3% to 10.1% in 2022. How many members did unions lose?** [They gained an estimated 273,000](https://www.bls.gov/news.release/archives/union2_01192023.htm).

Two Worlds gives an editor a way to challenge the headline. A fine-tuned Qwen3.5-4B reads the claim and the figures. A shared arithmetic checker builds two populations that fit both rates and lead to opposite conclusions. That gives the editor a question to take back to the reporter. **How large was the workforce in each year?**

[**Try the investigation**](https://sreenathmenon.com/two-worlds/) · [**Compare first answers**](https://sreenathmenon.com/two-worlds/#census) · [**Inspect the 44 recoveries**](https://sreenathmenon.com/two-worlds/review.html) · [**Replay ten studies**](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

**Qwen3.5-4B · Adaption AutoScientist · LoRA · Apache 2.0**

Use the included loader to map the Adaption tensor names. Download the full repository with `hf download sreenathmmenon/Two-Worlds-Qwen3.5-4B --local-dir two-worlds-model` and follow the Apple Silicon or CUDA instructions below. [Source and evaluation archive](https://github.com/sreenathmmenon/two-worlds) · [Kaggle mirror](https://www.kaggle.com/models/sreenathmenon/two-worlds).

[Original submission](https://github.com/sreenathmmenon/two-worlds/tree/6a5a0d082023844255f82a642f9fe88485783d49) · [Download the submitted snapshot](https://github.com/sreenathmmenon/two-worlds/archive/6a5a0d082023844255f82a642f9fe88485783d49.zip)

## Five times as many exact readings on Census data

I [published the test before inference](https://github.com/sreenathmmenon/two-worlds/commit/d628847308a76370854b9e5d38e12de06dd66fb7). The plain base, the same model given three examples and the trained specialist read the same 153 drafts. All seven fields had to match, including the unit, direction and threshold.

| First attempt | Plain 4B | Three examples | Two Worlds |
| --- | ---: | ---: | ---: |
| Exact readings out of 153 | 3 | 21 | **105** |
| Supported drafts approved out of 51 | 8 | 23 | **37** |
| Unsupported drafts approved out of 102 | 13 | 21 | **0** |

That is **+54.9 percentage points** in exact extraction over the three-example baseline. All 44 invalid readings counted as misses. After inspecting those cases, I built a reviewer that recovered all 44 in a separate replay without another model call. [Inspect all 459 first decisions](https://github.com/sreenathmmenon/two-worlds/blob/main/newsroom/acs/decisions.csv).

## Three more tests across labor, electricity and synthetic examples

- **Labor, first attempt.** Two Worlds and the three-example baseline each approved 13 of 51 drafts based on Bureau of Labor Statistics figures. All 13 specialist approvals had support. Only five of the prompted baseline’s did. Two specialist approvals had a correct verdict with incorrect fields. [Compare the approvals](https://sreenathmenon.com/two-worlds/#approvals).
- **Electricity, after review.** I locked 48 new claims from Our World in Data before generation. With identical review, the specialist matched every field on **48 of 48**, versus 39 prompted and 36 plain. It used two retries. On the 36 percentage-point claims, correct specialist verdicts rose from 19 under the previous review to 36. [Inspect the geography, evidence and arithmetic](https://sreenathmenon.com/two-worlds/review.html#energy).
- **Synthetic boundary cases, after review.** Two Worlds matched all 60 readings, versus 36 for the prompted base and 34 for the plain base. The specialist used one retry. None of the 108 rate pairs in the two new challenges appeared in training. [Check the cases](https://sreenathmenon.com/two-worlds/review.html#fresh).

I wrote the draft claims using figures from external publishers. Each test checks arithmetic on the displayed values. In 38 electricity cases, rounding alone could change the verdict. Editors can see those flags and request higher precision.

## How the model learned to ask for evidence

I built **206 sets of three examples**. Each set keeps the claim and rates fixed. Vary or hide the totals and the answer changes among supported, contradicted and insufficient evidence. Across a separate rewrite audit, Adaption Visualize exposed 55 changed verdicts in 1,676 comparable pairs. I checked [1,069 training examples](https://github.com/sreenathmmenon/two-worlds/blob/main/newsroom/Two-Worlds-Translator.csv) with Adaptive Data and an independent verifier, then fine-tuned the LoRA with AutoScientist.

## Exact readings with the same review rules

| Exact readings after review | Plain 4B | Three examples | Two Worlds |
| --- | ---: | ---: | ---: |
| Renewable electricity, 48 geographies | 36 | 39 | **48 / 48** |
| New synthetic rate pairs | 34 | 36 | **60 / 60** |
| Census development replay | 71 | 58 | **153 / 153** |

I kept all 44 invalid Census generations. The reviewer recovered 30 percentage-point readings and 14 count readings **without another model call**. Then I froze the electricity test locally before generation. Across those 48 constructed claims, the new reviewer raised correct percentage-point verdicts from 19/36 to 36/36 for the specialist. It used two retries overall. The synthetic replay used one. None of the 108 new rate pairs appeared in training.

The studies test arithmetic on displayed values. In the electricity test, 38 verdicts could change if the one-decimal inputs were rounded. The [review lab](https://sreenathmenon.com/two-worlds/review.html#energy) flags them. The live reader also holds conflicting units uncovered after the comparison. That safeguard left all 907 specialist records unchanged. The studies share some formats and cannot establish accuracy on arbitrary news articles.

## Full first-pass breakdown

I [froze 153 exercises before inference](https://github.com/sreenathmmenon/two-worlds/commit/d628847308a76370854b9e5d38e12de06dd66fb7) using [US Census Bureau rates](https://www2.census.gov/library/publications/2025/demo/acsbr-024.pdf#page=8) from a new publisher and topic. For every state and D.C., I wrote three drafts about the same two rates. None of the 51 pairs appeared in the adapter training set.

| First attempt on the Census exercises | Plain 4B | Three examples | Two Worlds |
| --- | ---: | ---: | ---: |
| All fields exact, primary measure | 3 | 21 | **105** |
| Correct verdicts out of 153 | 12 | 73 | **107** |
| All three verdicts correct out of 51 | 0 | 0 | 17 |
| Supported drafts approved out of 51 | 8 | 23 | 37 |
| False approvals out of 102 | 13 | 21 | **0** |
| Invalid readings counted as misses | 117 | 18 | 44 |

**Earlier review experiment.** The prompted base led on percentage-point drafts, 44 to 20. Two Worlds led on relative changes, 50 to 26. A separate replay gave each system one retry on invalid output and identical validation rules. Two Worlds produced 147 correct proposals versus 61 prompted and 73 plain. It changed or retried 48 cases and held six, including one originally correct decision. The system still requires editorial review.

On the first attempt, Two Worlds approved 37 of the 51 supported drafts. It approved none of the 102 contradicted or undecidable ones. Of the 46 misses, 44 failed validation and two were wrong decisions. The claims use templates, the jurisdictions recur, and the rates are treated as exact for arithmetic. This test cannot establish safety on unscripted articles. [Inspect all three models](https://sreenathmenon.com/two-worlds/#census) · [Download the decisions](https://github.com/sreenathmmenon/two-worlds/blob/main/newsroom/acs/decisions.csv)

On a separate [51-claim labor study](https://sreenathmenon.com/two-worlds/#approvals), the three-example model and Two Worlds each approved 13 claims. **Five of the prompt’s approvals and all 13 of the specialist’s were supported.** Only one approval overlapped. Two specialist approvals had incorrect fields despite the correct verdict. Nine invalid first responses counted as misses.

[Read the full analysis and separate retry study](https://github.com/sreenathmmenon/two-worlds/blob/main/newsroom/acs/Results.md). All three systems used the same arithmetic checker. All comparisons preserve the model weights and raw first responses.

## Results on Adaption

The [platform chart](Platform.png) shows **77% adapted and 23% base** on evaluations derived from this training dataset. This is a head-to-head preference measure. It does not imply 77% accuracy or a contest rank. Do not combine it with scores from the original auditor or the independently trained Colab adapter.

## Training

I selected the 1,069 unique translation examples in the original training partition and verified the structured answers against an independent implementation. Each question concerns counts, percentages, percentage points, or overlap. Adaption Adaptive Data ran checklist verification with no expansion. I retained both original columns. AutoScientist ran supervised fine-tuning on a single H100 with Qwen3.5-4B, LoRA rank 64, alpha 128, dropout 0.05, three epochs, learning rate 0.0001, cosine schedule and 6% warmup. The checkpoint retains its exported key names. Use a supplied loader.

## Arithmetic checks

On the existing 204-question synthetic holdout, the four-bit local version recovered complete programs for 200 claims. The common arithmetic checker obtained 200 correct verdicts, no false approvals and all 60 complete triples. Four zero-rate controls returned a number in the count field that was required to be null. They counted as errors. The checker constructed 60 valid pairs of counterexamples on ambiguous questions. The model supplies the fields, while the checker supplies the arithmetic.

The more difficult 120 signed comparisons use different language. Before any change to the comparison operator, 50 verdicts were correct and 48 programs invalid. A separate language check improved this to 71. The full desk routes unusable readings to review and can request a second interpretation from another model. On a distinct subset of 100 count questions based on published rates, the specialist recovered 96 exact programs. The full model comparison is in the evidence kit.

## Additional comparisons

In a later run using the same MLX base, inputs and arithmetic checker on 48 table claims, C recovered 48 exact programs and 48 correct decisions. The prompted base answered 45 correctly and the plain base 17. The prompted base got all 48 on a previous accelerator run. On 36 questions constructed from published rates, C answered 32 correctly versus 21 and 11 respectively. C extracted all fields on 26 of those 36 questions. These tests reuse earlier evaluation inputs.

On 12 new stories, changing only the denominators, C solved all versions for nine stories. Neither baseline completed one. Excluding two stories whose numeric pairs appeared in training leaves eight complete stories out of ten. These are internal tests on one type of claim. The separate evidence archive contains the input manifests, raw text, comparison scripts and the interactive source investigation.

## A separate source check

I held back the worker totals and member counts for every jurisdiction in [BLS Table 5, 2021–22](https://www.bls.gov/news.release/archives/union2_01192023.htm). Only an exact program with two independently verified hypothetical populations earns a point. C with the common checker scored 38 of 51, versus 14 for three examples and zero for the plain base. All prompts lacked totals, so label accuracy would be uninformative. A retrospective field check improved this to 50 proposals with valid proofs.

I then froze an additional [2023–24 test](https://www.bls.gov/news.release/archives/union2_01282025.htm) with 17 examples per verdict. No numeric pair repeats from training or the earlier BLS table. With the same arithmetic checker, C answered 42 of 51 correctly on the first pass. Nine outputs failed validation. Of the 42 usable readings, 40 matched every reference field. The prompted and plain controls got 24 and 14 decisions correct. C falsely approved 0 of 34 unproven or contradicted claims, versus 8 and 9. Four supported items were unusable. The claimed outcome is performance on constructed arithmetic exercises using displayed rates as exact. Sampling uncertainty and source accuracy are separate.

## Later-release diagnostic with identical tools

With one retry for each invalid output and the same field review available to all three systems, the specialist and checker produced 51 correct decisions and 51 exact interpretations on these 51 later-release cases. The three-example system got 28 decisions and 14 exact interpretations. The plain system got 24 and 17. C used nine retries. Nine comparison checks changed a reading, seven of them on retried cases. Eleven distinct items involved intervention. This supplementary comparison was added after seeing first-pass results. It describes an assisted system on this particular release. It cannot establish perfect performance on new inputs.

## Earlier retry experiment

A single retry on all seven invalid readings across the 204-claim and 36-claim studies recovered seven correct programs. Every first-attempt score above still counts those failures. On 120 signed comparisons the raw model gave 50 correct decisions. Retrying all 48 invalid responses yielded 75 correct, including 23 newly issued wrong decisions. With a separate magnitude-direction rule this became 113 correct with zero false approvals on replay. Those are retrospective system results. Always check the actual interpretation.

## Run on Apple Silicon

Use Python 3.12 on macOS with an Apple Silicon GPU. Unpack the complete folder, then run these commands from that directory. The first run fetches a pinned 4-bit base from Hugging Face. Expect precision-dependent differences.

```sh
python3 -m pip install -r requirements-mlx.txt
python3 fetch_model.py
python3 predict.py --evidence 'The share rose from 20% to 30%. The two totals are unknown.' --claim 'More readers returned.'
```

## Run on a CUDA GPU

Use Python 3.11 or newer and a compatible CUDA PyTorch build. The GPU loader uses the same name mapping and tensor checks as the original Adaption auditor. The new adapter was independently exercised locally in MLX.

```sh
python -m pip install -r requirements.txt
python infer.py --evidence 'The share rose from 20% to 30%. The two totals are unknown.' --claim 'More readers returned.'
```

## Interpretation

A larger share can coexist with a smaller count. On the example above, a valid reading leaves both totals unspecified. A pair of hypothetical populations can demonstrate the ambiguity. Inspect the translated fields before trusting the arithmetic. Rounding, time order and signed comparisons can reverse decisions. The model cannot establish source truth or causation. It is intended for assisted editorial review. The standalone commands keep the selected generation in `raw`. An invalid translation triggers one retry with the exact training instruction. The original invalid text remains in `first_attempt`. Every retry needs human review. Any rule-based suggestions appear under `changes`. A plain count comparison may receive a proposed null instead of an extraneous threshold or an explicit calendar year. For an unambiguous magnitude of decrease the checker may reverse the comparison direction. Conflicting signs or reversed displayed rates trigger a hold. These safeguards are supplemental. The primary numbers above score the original response. The CUDA script is provided for replication and has been syntax checked. The packaged inference smoke test uses MLX.
