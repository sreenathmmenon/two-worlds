# Two Worlds

**The US union membership rate fell from 10.3% to 10.1% in 2022. How many members did unions lose?** [They gained an estimated 273,000](https://www.bls.gov/news.release/archives/union2_01192023.htm).

Two Worlds gives an editor a way to challenge the headline. A fine-tuned Qwen3.5-4B reads the claim and the figures. A shared arithmetic checker builds two populations that fit both rates and lead to opposite conclusions. That gives the editor a question to take back to the reporter. **How large was the workforce in each year?**

[**Try the investigation**](https://sreenathmenon.com/two-worlds/) · [**Compare first answers**](https://sreenathmenon.com/two-worlds/#census) · [**Inspect the 44 recoveries**](https://sreenathmenon.com/two-worlds/review.html) · [**Replay ten studies**](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

[![The same fall in rates can mean either 81 more members or 20 fewer](two-worlds-figure.png)](https://sreenathmenon.com/two-worlds/)

[Scorecard](scorecard.json) · [Hugging Face](https://huggingface.co/sreenathmmenon/Two-Worlds-Qwen3.5-4B) · [Kaggle](https://www.kaggle.com/models/sreenathmenon/two-worlds) · [Open in Colab](https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Audit.ipynb) · [Audit raw answers](https://sreenathmenon.com/two-worlds/newsroom/specialist77/Judge%20walkthrough.html)

[Original submission](https://github.com/sreenathmmenon/two-worlds/tree/6a5a0d082023844255f82a642f9fe88485783d49) · [Download the submitted snapshot](https://github.com/sreenathmmenon/two-worlds/archive/6a5a0d082023844255f82a642f9fe88485783d49.zip)

The interactive report uses recorded model responses. The calculations run locally in the browser.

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

## Detailed Census results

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

See [the study and the separate review workload](newsroom/acs/Results.md). The first-pass table excludes retries.

## More first-response comparisons

The LoRA adapter translates a source excerpt and a draft into numbers, units, totals and a comparison. The same arithmetic checker evaluates the plain base model, the base model prompted with three examples and the trained specialist. If the facts permit opposite outcomes, it constructs two populations and verifies both. Editors can see the assumptions, the missing evidence and a narrower rewrite.

| First response, same 4-bit MLX runtime | Base | Base + 3 examples | Two Worlds C |
| --- | ---: | ---: | ---: |
| Correct verdicts on 204 synthetic claims | 31 | 114 | **200** |
| Exact readings with two verified counterexamples on 51 state and D.C. cases | 0 | 14 | **38** |
| Correct verdicts on 51 later-year claims, balanced across three labels | 14 | 24 | **42** |
| False approvals among the 34 unsupported or false later-year claims | 9 | 8 | **0** |
| Correct verdicts on 120 signed comparisons | 38 | **80** | 50 |

The [training chart](newsroom/specialist77/Platform.png) shows a separate 77% to 23% platform preference. The 204 questions were reused for model development. The state exercises use original claims and BLS figures. The [first study](newsroom/bls51/) scores complete proofs because every case lacks totals. The [later study](newsroom/forward51/) includes 17 supported, 17 contradicted and 17 undecidable claims. Nine unusable specialist outputs count as misses.

One retry plus identical field checks yielded 51/51 correct decisions on the later study, versus 28 and 24. This was a retrospective replay. [Inspect the 11 interventions and 40 unchanged cases](newsroom/second51/receipts.json). Signed comparisons remain a weakness. See [all results and limitations](newsroom/specialist77/README.md). These exercises assume exact displayed rates. They do not measure sampling uncertainty or establish the reliability of a source.

## Reproduce the evidence

[Run the offline Kaggle notebook](https://www.kaggle.com/code/sreenathmenon/two-worlds-audit-153-answers-from-three-models) to check the SHA-256 of the mounted adapter, count the 256 tensors and replay all 153 later-year responses with its own checker. Version 1 ran successfully on Kaggle.

[Open the audit in Colab](https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Audit.ipynb) and choose **Runtime → Run all**. The notebook recomputes 612 first responses on a CPU across the 51 labor and 153 Census exercises. It also recomputes the reviewed decisions on electricity, synthetic and Census claims and lets you inspect any of the 44 recovered readings. [Read the notebook here](Audit.ipynb).

Download the [source ZIP](https://github.com/sreenathmmenon/two-worlds/archive/refs/heads/main.zip), extract it and open `Start here.html` offline. With Python 3.12 or newer, run this from the extracted folder.

```sh
python3 -BS verify_precision.py
```

This verifies all ten studies, the review versions and the additional unit check. It checks SHA-256 hashes and recomputes scores from stored responses in a temporary folder. It needs neither weights nor network access. See [the evaluation protocol](newsroom/specialist77/Protocol.md) and [later test design](newsroom/forward51/Protocol.md).

## Run a new claim

Use the [model repository](https://huggingface.co/sreenathmmenon/Two-Worlds-Qwen3.5-4B) for the full inference code and adapter. The supplied loader maps Adaption's tensor names. On Apple Silicon with Python 3.12 and the Hugging Face CLI, use a fresh environment.

```sh
hf download sreenathmmenon/Two-Worlds-Qwen3.5-4B --local-dir two-worlds-model
cd two-worlds-model
python3 -m pip install -r requirements-mlx.txt
python3 fetch_model.py
python3 predict.py --evidence 'The share rose from 20% to 30%. The two totals are unknown.' --claim 'More readers returned.'
```

The first run downloads a pinned public base. Inspect the extracted fields before using the answer. For this example, 20 of 100 to 30 of 100 and 200 of 1,000 to 30 of 100 give opposite conclusions. The adapter and checker should ask for both totals.

## Scope and attribution

The released checkpoint is **Adaption C**. Earlier auditors, Colab experiments and the multi-model desk are preserved as research history. Replaying their stored outputs works without those additional weights. The historical desk launcher requires separate local checkpoints. Use the specialist instructions above for fresh inference. The CUDA loader has been syntax-checked only.

See [data sources](Data.md), [training and evaluation notes](newsroom/Review.md), [license](LICENSE) and [notices](NOTICE). The adapter SHA-256 is `d487227bce74abf34c9bec69ceff91d98fe1152754aa8811514bec636475e8ae`.
