# Two Worlds

**Would you print “Fewer workers belonged to a union” if the membership rate fell from 10.3% to 10.1%?** In the [US release](https://www.bls.gov/news.release/archives/union2_01192023.htm), estimated membership actually grew by 273,000. Two Worlds shows why the rates alone cannot settle the headline.

[**Try the interactive investigation**](https://sreenathmenon.com/two-worlds/) · [Hugging Face weights](https://huggingface.co/sreenathmmenon/Two-Worlds-Qwen3.5-4B) · [Kaggle weights](https://www.kaggle.com/models/sreenathmenon/two-worlds) · [Audit individual responses](https://sreenathmenon.com/two-worlds/newsroom/specialist77/Judge%20walkthrough.html) · [Scorecard](scorecard.json)

Choose an answer, switch the second workforce from 10,000 to 11,000 and reveal the published estimates. The interactive report uses recorded model responses. All of its calculations run in the browser.

## A newsroom test you can challenge

[**Change one denominator**](https://sreenathmenon.com/two-worlds/) · [**Inspect every correction**](https://sreenathmenon.com/two-worlds/review.html) · [**Reproduce all ten studies**](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

A reporter sees a falling percentage. An editor wants to know whether the number of people fell. Two Worlds can show two populations that fit the same rates and give opposite answers. That gives the editor a precise follow-up question before publication.

**What the fine-tune learned.** On 153 Census exercises published before inference, the Adaption specialist extracted every field correctly **105 times on the first attempt**, compared with 21 for the same base given three examples and 3 for the plain base. It approved 37 supported drafts and **zero of 102** contradicted or undecidable ones. The three-example model approved 23 supported drafts and 21 others.

**What the reviewer adds.** Every reader gets the same arithmetic checker and review rules. Compare the full extraction, including the unit, direction and threshold, so a lucky verdict earns no credit in this table.

| Exact readings after review | Plain 4B | Three examples | Two Worlds |
| --- | ---: | ---: | ---: |
| Renewable electricity, 48 geographies | 36 | 39 | **48 / 48** |
| New synthetic rate pairs | 34 | 36 | **60 / 60** |
| Census development replay | 71 | 58 | **153 / 153** |

I kept all 44 invalid Census generations. The reviewer recovered 30 percentage-point readings and 14 count readings **without another model call**. Then I froze the electricity test locally before generation. Across those 48 constructed claims, the new reviewer raised correct percentage-point verdicts from 19/36 to 36/36 for the specialist. It used two retries overall. The synthetic replay used one. None of the 108 new rate pairs appeared in training.

The studies test arithmetic on displayed values. In the electricity test, 38 verdicts could change if the one-decimal inputs were rounded. The [review lab](https://sreenathmenon.com/two-worlds/review.html#energy) flags them. The live reader also holds conflicting units uncovered after the comparison. That safeguard left all 907 specialist records unchanged. The studies share some formats and cannot establish accuracy on arbitrary news articles.

## Which headlines would you approve?

On a separate [51-claim labor study](https://sreenathmenon.com/two-worlds/#approvals), the three-example model and Two Worlds each approved 13 claims. **Five of the prompt’s approvals and all 13 of the specialist’s were supported.** Only one approval overlapped. Two specialist approvals had incorrect fields despite the correct verdict. Nine invalid first responses counted as misses.

[Try your own numbers](https://sreenathmenon.com/two-worlds/#lab) with or without totals. Toggle rounding to see what a reported zero can hide. This calculator runs locally. The scored comparisons use saved model responses.

## Does it transfer to another publisher?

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

## What changed after training?

Adaption AutoScientist fine-tuned Qwen3.5-4B on [1,069 verified training examples](newsroom/Two-Worlds-Translator.csv). The LoRA adapter translates a source excerpt and a draft into numbers, units, totals and a comparison. The same arithmetic checker evaluates the plain base model, the base model prompted with three examples and the trained specialist. If the facts permit opposite outcomes, it constructs two populations and verifies both. Editors can see the assumptions, the missing evidence and a narrower rewrite.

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
