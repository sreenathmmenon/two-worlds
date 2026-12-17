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
# Two Worlds · Can the same rates tell opposite stories?

[Try the interactive investigation](https://sreenathmmenon.github.io/two-worlds/) · [Source, scores and raw responses](https://github.com/sreenathmmenon/two-worlds) · [Training examples](https://github.com/sreenathmmenon/two-worlds/blob/main/newsroom/Two-Worlds-Translator.csv)

**Adaption AutoScientist · Qwen3.5-4B · LoRA · Specialist C**

A return rate rises from 20% to 30%. Did more readers come back? With 100 readers each year, 20 becomes 30. With 1,000 then 100 readers, 200 becomes 30. Both answers fit. Two Worlds shows the editor what to ask for next.

**Use the included loader.** This is an adapter with the original Adaption tensor names. Download the full repository with `hf download sreenathmmenon/Two-Worlds-Qwen3.5-4B --local-dir two-worlds-model`, then run the commands below inside that directory. The interactive report uses recorded outputs and runs without downloading weights.

When a draft claims that more people returned, the crucial question is whether the evidence supplies two counts or just two rates. This adapter translates a short English excerpt and a draft claim into a typed arithmetic problem. The supplied checker can construct two hypothetical populations when either outcome is possible.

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

## What the retry changes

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
