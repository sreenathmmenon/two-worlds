<h1 align="center">Two Worlds</h1>

<p align="center"><strong>Can a falling rate hide a rising count?</strong><br>
Two Worlds checks statistical headlines and shows editors which missing fact could reverse the story.</p>

<p align="center"><strong>Live demo → <a href="https://sreenathmenon.com/two-worlds/">https://sreenathmenon.com/two-worlds/</a></strong><br>
Move the workforce slider, then reveal the published counts. No sign-in or download required.</p>

**[Watch the 60-second demo](https://sreenathmenon.com/two-worlds/film/Two-Worlds-60s.mp4)** · **[Run a new claim on a Colab GPU](https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Two-Worlds-Live.ipynb)** · [See the T4 outputs](film/T4-run.txt)

**[Play the 24-race challenge →](https://sreenathmenon.com/two-worlds/grid.html)** · Australia and Saudi Arabia had the same totals. A headline was true in one race and false in the other. Can you tell which?

## 63 justified approvals. Zero unsupported.

**[98.5% exact on the first attempt · Explore the evidence →](https://sreenathmenon.com/two-worlds/external.html)**

On 136 distinct questions built from Australian, UK and Eurostat releases, Two Worlds recovered all seven fields on **134**. The same Qwen3.5-4B model got **115** with three examples and **47** without. Two Worlds kept every exact reading the prompted model got right and added **19**.

| First attempt | Two Worlds | Three examples | Plain Qwen |
| --- | ---: | ---: | ---: |
| Supported claims approved | **63/63** | 63/63 | 33/63 |
| Unsupported claims approved | **0/73** | 11/73 | 15/73 |

**[136/136 after review](https://sreenathmenon.com/two-worlds/external.html#review)** · The existing reviewer fixed both invalid count readings without a retry. Both count as misses above. [Replay all 534 responses](https://github.com/sreenathmmenon/two-worlds/tree/main/external) across this test and a separate UK inflation check.

<a href="https://sreenathmenon.com/two-worlds/">
  <picture>
    <source media="(max-width: 620px)" srcset="assets/two-worlds-mobile.gif">
    <img src="assets/two-worlds.gif" width="100%" alt="A fall from 10.3% to 10.1% can turn 1,030 union members into 1,111 if the workforce grows to 11,000, or into 1,010 if it stays at 10,000.">
  </picture>
</a>

**What actually happened?** In 2022, US union membership [grew by an estimated 273,000](https://www.bls.gov/news.release/archives/union2_01192023.htm) as the rate fell. The workforce grew faster. Both hypothetical examples above fit the rates, so an editor needs both workforce totals to check a claim about the count.

## Same totals, opposite headlines

Ten of twenty drivers had a top-ten grid position. Fourteen completed the full distance. **Did at least nine do both?** The totals allow four to ten. The records show nine in Australia and eight in Saudi Arabia.

[**Explore the two races**](https://sreenathmenon.com/two-worlds/grid.html) · [Protocol committed before inference](https://github.com/sreenathmmenon/two-worlds/commit/2b0064b3dc95691ed0fbcf13a909640a28334677) · [First responses and local replay](grid/README.md)

| 2025 season · 24 races | Complete races /24 | Exact readings /72 | Input tokens |
|---|---:|---:|---:|
| **Two Worlds, no examples** | **24** | **72** | **17,266** |
| Plain Qwen | 6 | 28 | 17,266 |
| Qwen with three mixed examples | 23 | 69 | 76,666 |
| Qwen with three overlap examples | 24 | 72 | 75,730 |
| Dedicated rules | 24 | 72 | — |

All five trained checkpoints got all three decisions right in all 24 races. **Two Worlds matched task-specific prompting with 77% fewer input tokens.** Prompt length excludes generation, caching and training. We constructed 72 headlines from 479 driver results using four repeated formats. Of 24 headlines that needed more evidence, 13 turned out true and 11 false. Two Worlds held all 24. [Check the sources, including two missing lap counts in Las Vegas](https://sreenathmenon.com/two-worlds/grid.html#method).

**More external challenges · Same adapter**

- **[12 of 16 reversals](https://sreenathmenon.com/two-worlds/field-check.html#matches)** · In 16 Premier League match pairs, shot accuracy and the number of shots on target moved in opposite directions. Two Worlds judged 12 pairs correctly both before and after seeing the totals. Both baselines scored 0/16.
- **[41 ahead · 10 tied · 0 behind](https://sreenathmenon.com/two-worlds/field-check.html#jurisdictions)** · Two Worlds matched all seven fields more often than the three-example baseline in 41 of 51 Census jurisdictions. They tied in the other 10.

## What would an editor approve?

**22 more justified approvals. 40 fewer unsupported ones.** Across 335 first responses, Two Worlds approved **105 of 123** supported claims and **0 of 212** claims without sufficient support. The three-example base approved **83** and **40** respectively. Two Worlds had 60 invalid readings versus 24 for the prompted base. All counted as misses.

On a new Canadian exercise both readers got all 110 rate comparisons right. With totals missing, Two Worlds proved both outcomes on 14 of 21 first attempts. The prompted base proved none. Overall, Two Worlds got **124/131 exact on the first attempt** and **131/131 after seven retries**. On the same four-bit setup, the released adapter also led four fresh training runs across the three studies, **269/335 exact versus 246/335** for the closest rerun.

[**Inspect the evidence and all 335 decisions →**](https://sreenathmenon.com/two-worlds/field-check.html) · [Original submission](https://github.com/sreenathmmenon/two-worlds/tree/6a5a0d082023844255f82a642f9fe88485783d49)

*Post-submission evaluation · 17 December 2026. This descriptive comparison combines an internally scored Statistics Canada exercise with two earlier US studies. The released model and checker are unchanged.*

## External challenges

### Would another training run still beat prompting?

[Compare all five trained checkpoints](https://sreenathmenon.com/two-worlds/field-check.html#repeats) on 335 US and Canadian exercises. All five beat the three-example baseline on exact first readings.

**[50 gains that survived all five runs](https://sreenathmenon.com/two-worlds/field-check.html#agreement)** · All five trained readers got the same 50 questions exactly right where prompting missed a field. In 26 the verdict changed too. Across all 335, the released reader gained 147 exact readings and lost 14 against prompting. [Recheck the pairs](grid/stability.py).

| All seven fields exact | First readings out of 335 |
| --- | ---: |
| Qwen with three examples | 136 |
| Two additional Adaption runs | 219 and 210 |
| Two separate Colab training seeds | 219 and 246 |
| Released Two Worlds | **269** |

Every row used the same four-bit evaluation setup. Training settings differed. These are follow-up comparisons on the same 335 cases, including Census. [Inspect each answer](field-check.csv).

### What did the adapter learn?

On 68 relative-change exercises from the Census and BLS sets, Two Worlds extracted all seven fields on **67**, compared with **4** for prompted Qwen. Correct verdicts were 67 versus 36. On the 68 US percentage-point exercises, prompted Qwen gave more correct verdicts, 55 versus 30. These are retrospective slices of the 335 cases. In the [South Dakota example](newsroom/acs/gold.jsonl#L26), [prompted Qwen](newsroom/acs/three.jsonl#L26) checked a change in points. [Two Worlds](newsroom/acs/specialist.jsonl#L26) recognized a relative change and prevented an unsupported approval.

**When are rules enough?** A parser written after seeing the formats matched 334/335 on the US and Canadian exercises and 136/136 on the structured labour test. Its reach narrowed on different formats. On the 84 transfer cases, Two Worlds matched 74 readings and the parser matched 24. On the 36 evidence switches the counts were 33 and 7. After we added support for these layouts, the extended parser got all 84 and all 36 right. Both comparisons are retrospective. [See which rules changed the outcome](Format-check.md).

**5× as many exact readings on Census data.** On the first attempt, Two Worlds extracted every field correctly on **105 of 153** drafts. The same Qwen3.5-4B model got 21 with three examples and 3 without them. That puts Two Worlds **54.9 percentage points ahead** of the prompted baseline.

I wrote and scored these challenges using figures from the US Census Bureau, the Bureau of Labor Statistics (BLS) and Our World in Data. **Base** is the plain 4B model. **3-shot** gives it three examples. All three readers use the same arithmetic checker.

### First attempts

| Test | Two Worlds | 3-shot | Base |
| :--- | ---: | ---: | ---: |
| [Census](https://sreenathmenon.com/two-worlds/#census) · exact readings out of 153 | **105** | 21 | 3 |
| [BLS](https://sreenathmenon.com/two-worlds/#states) · complete proofs out of 51 | **38** | 14 | 0 |
| [BLS follow-up](https://sreenathmenon.com/two-worlds/#approvals) · correct verdicts out of 51 | **42** | 24 | 14 |

### Which headlines would an editor approve?

- **Health insurance.** Two Worlds approved 37 of 51 supported drafts and **0 of 102 unsupported drafts**. The prompted baseline approved 23 supported and 21 unsupported drafts. [Inspect all 459 first responses](newsroom/acs/decisions.csv).
- **Union membership.** Two Worlds and the prompted baseline each approved 13 headlines. **All 13 specialist approvals** had support, compared with **5 of 13** for the baseline. Two specialist approvals had a correct verdict despite an incorrect field. [Compare the headlines side by side](https://sreenathmenon.com/two-worlds/#approvals).

### Renewable electricity with the same review rules

**48 geographies, 48 exact readings.** I locked the electricity test locally before generation. With identical review, Two Worlds matched all 48 readings, versus 39 for the prompted model and 36 for the plain base. The specialist used two retries. [Explore the electricity challenge](https://sreenathmenon.com/two-worlds/review.html#energy).

<details>
<summary><strong>Study design and full first-attempt results</strong></summary>

I [published the Census test before inference](https://github.com/sreenathmmenon/two-worlds/commit/d628847308a76370854b9e5d38e12de06dd66fb7). For each state and D.C., I wrote three claims using [Census Bureau uninsured rates](https://www2.census.gov/library/publications/2025/demo/acsbr-024.pdf#page=8). None of the 51 rate pairs appeared in adapter training. The three systems ran in the same 4-bit MLX environment. An exact reading had to match all seven fields, including the direction and threshold.

| Census | Two Worlds | 3-shot | Base |
| :--- | ---: | ---: | ---: |
| All fields exact out of 153 | **105** | 21 | 3 |
| Correct verdicts out of 153 | **107** | 73 | 12 |
| All three verdicts correct out of 51 groups | **17** | 0 | 0 |
| Valid approvals out of 51 | **37** | 23 | 8 |
| False approvals out of 102 | **0** | 21 | 13 |
| Invalid, scored as misses | 44 | **18** | 117 |

The prompted model did better on percentage-point verdicts, 44 to 20. Two Worlds did better on relative changes, 50 to 26. The model missed 46 verdicts overall, including 44 invalid outputs and two wrong decisions.

The first [labor study](newsroom/bls51/Protocol.md) hides both workforce totals in every case. A correct answer must demonstrate two possible populations. The [later study](newsroom/forward51/Protocol.md) balances 17 supported, 17 contradicted and 17 undecidable drafts. Nine invalid specialist outputs count as misses. A later replay with one retry and field checks yielded 51 correct decisions versus 28 prompted and 24 plain. [Inspect the 11 interventions](newsroom/second51/receipts.json).

[Full Census analysis](newsroom/acs/Results.md) · [Electricity protocol](newsroom/precision/energy/Protocol.md) · [Machine-readable scorecard](scorecard.json)

</details>

## How Two Worlds works

1. **Read the claim.** A Qwen3.5-4B LoRA trained with Adaption AutoScientist extracts the rates, units, population totals and comparison.
2. **Check the arithmetic.** A shared checker tests the claim. If opposite conclusions fit, it constructs and verifies an example of each.
3. **Ask for evidence.** The editor sees the missing fact and a narrower rewrite. [Try your own rates](https://sreenathmenon.com/two-worlds/#lab) or [inspect the raw model answers](https://sreenathmenon.com/two-worlds/newsroom/specialist77/Judge%20walkthrough.html).

### Training the model to recognize missing evidence

I built **206 sets of three examples**. Each set holds the wording and rates fixed. Changing or hiding the totals changes the verdict. For example, take the claim **“More readers returned”** when the return rate rose from 20% to 30%.

| Readers in each period | Returning readers | Verdict |
| :--- | :--- | :--- |
| 500 → 500 | 100 → 150 | Supported |
| 1,000 → 500 | 200 → 150 | Contradicted |
| Both totals hidden | Both outcomes fit | Insufficient evidence |

In a separate rewrite audit, Adaption Visualize exposed **55 changed verdicts** in 1,676 comparable pairs. I checked [1,069 training examples](newsroom/Two-Worlds-Translator.csv) with Adaptive Data and an independent verifier, then trained the adapter with AutoScientist. [Explore the dataset design](Data.md).

## What review changed

[Inspect all 44 invalid Census responses](https://sreenathmenon.com/two-worlds/review.html). I built the reviewer after inspecting these failures. It recovered 30 percentage-point readings and 14 count readings **without another model call**. The original responses remain visible and count as misses in the first-attempt scores.

I then tested new electricity and synthetic claims using the same review rules for all three readers. None of the 108 new rate pairs appeared in training.

| Reviewed | Two Worlds | 3-shot | Base |
| :--- | ---: | ---: | ---: |
| [Energy](https://sreenathmenon.com/two-worlds/review.html#energy) | **48 / 48** | 39 | 36 |
| [Synthetic](https://sreenathmenon.com/two-worlds/review.html#fresh) | **60 / 60** | 36 | 34 |
| Census replay | **153 / 153** | 58 | 71 |

The synthetic replay used one specialist retry. On 36 electricity claims about percentage points, correct specialist verdicts rose from **19 to 36** under the new review rules. The review lab flags 38 of 48 electricity verdicts that could change with rounding. [Review the methods, retries and individual decisions](Review.md).

<details>
<summary><strong>Other comparisons and limits</strong></summary>

On 204 synthetic claims reused during development, first-attempt verdicts were correct on 200 for Two Worlds, 114 for the prompted model and 31 for the plain base. On 120 signed comparisons, the prompted model led with 80 correct versus 50 for Two Worlds and 38 for the plain base.

The [training chart](newsroom/specialist77/Platform.png) reports a separate 77% to 23% platform preference. The [model card](newsroom/specialist77/README.md) explains the distinction between preference, verdict accuracy and field accuracy.

The studies use constructed claims, repeated formats and displayed values. They do not establish reliability on arbitrary articles, source accuracy or statistical significance. The live reader also holds conflicting units identified after the comparison. That safeguard left all 907 specialist records unchanged. Editorial review remains essential.

</details>

## Reproduce the evidence

[Download the source ZIP](https://github.com/sreenathmmenon/two-worlds/archive/refs/heads/main.zip), extract it and run this command in the extracted folder with Python 3.12 or newer.

```sh
python3 -BS verify_precision.py
```

The command verifies file hashes and replays **907 specialist records across ten studies** from saved responses. It runs offline without model weights. Open `Start here.html` for the interactive report.

| Resource | What you can check |
| :--- | :--- |
| [Colab audit](https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Audit.ipynb) | Recompute 612 first responses on CPU and explore individual recoveries. Choose **Runtime → Run all**. |
| [Kaggle notebook](https://www.kaggle.com/code/sreenathmenon/two-worlds-audit-153-answers-from-three-models) | Verify the adapter hash, count 256 tensors and replay 153 labor responses. |
| [Evaluation protocol](newsroom/specialist77/Protocol.md) | Inspect the checkpoint selection, inference settings and scoring rules. |

## Run a new claim

Download the adapter and inference code from **[Hugging Face](https://huggingface.co/sreenathmmenon/Two-Worlds-Qwen3.5-4B)** or **[Kaggle](https://www.kaggle.com/models/sreenathmenon/two-worlds)**. The supplied loader maps Adaption’s tensor names.

<details>
<summary><strong>Apple Silicon quickstart and expected answer</strong></summary>

Use a fresh Python 3.12 environment with the Hugging Face CLI installed. The first run downloads a pinned public base.

```sh
hf download sreenathmmenon/Two-Worlds-Qwen3.5-4B --local-dir two-worlds-model
cd two-worlds-model
python3 -m pip install -r requirements-mlx.txt
python3 fetch_model.py
python3 predict.py \
  --evidence 'The share rose from 20% to 30%. The two totals are unknown.' \
  --claim 'More readers returned.'
```

Expected verdict **INSUFFICIENT**. With 100 readers in both periods, 20 becomes 30. With 1,000 readers followed by 100, 200 becomes 30. Ask for both totals and inspect the extracted fields.

The public checkpoint is Adaption C. The [GPU notebook](https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Two-Worlds-Live.ipynb) loaded the pinned public base and adapter on a Tesla T4. It verified all 256 adapter tensors before generating. All four demonstration verdicts matched their references. The editable fifth example also produced the expected two worlds. [Read the actual output](film/T4-run.txt). These examples exercise the loader and arithmetic checker. The scored studies use the separate four-bit MLX configuration. The historical multi-model desk requires separate local checkpoints. You can replay its saved outputs without downloading those weights.

Adapter SHA-256 `d487227bce74abf34c9bec69ceff91d98fe1152754aa8811514bec636475e8ae`

</details>

---

[Original submission](https://github.com/sreenathmmenon/two-worlds/tree/6a5a0d082023844255f82a642f9fe88485783d49) · [Submitted ZIP](https://github.com/sreenathmmenon/two-worlds/archive/6a5a0d082023844255f82a642f9fe88485783d49.zip) · [Training notes](newsroom/Review.md) · [License](LICENSE) · [Notices](NOTICE)
