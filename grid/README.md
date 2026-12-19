# Which headlines survive the evidence?

[**Try the race desk**](https://sreenathmenon.com/two-worlds/grid.html) · [Protocol before inference](https://github.com/sreenathmmenon/two-worlds/commit/2b0064b3dc95691ed0fbcf13a909640a28334677) · [Source comparison](cross.csv) · [Machine-readable scores](results.csv)

The [Australian](https://www.formula1.com/en/results/2025/races/1254/australia/race-result) and [Saudi Arabian](https://www.formula1.com/en/results/2025/races/1258/saudi-arabia/race-result) Grands Prix give us two real worlds. Both listed 20 drivers. Ten had grid positions 1–10, and 14 drivers recorded as many laps as the winner. A headline claims that at least nine did both. The overlap could be as low as four or as high as ten. Only the driver records resolve it. **Nine in Australia. Eight in Saudi Arabia.**

## First attempts

Every race contributes a supported, contradicted and unresolved claim. The primary score counts a race only when all three decisions are correct. Exact means all six overlap fields match. The control readers share Qwen3.5-4B, four-bit MLX and the same checker. Select any reader below to see its first answers.

| Reader | Complete races /24 | Exact /72 | Correct /72 | Invalid | Valid approvals /24 | Unsupported approvals /48 | Correct holds /24 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Two Worlds](specialist-first.jsonl) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |
| [Plain Qwen](plain-first.jsonl) | 6 | 28 | 34 | 29 | 13 | 6 | 14 |
| [Qwen · 3 mixed examples](three-first.jsonl) | 23 | 69 | 71 | 0 | 24 | 1 | 24 |
| [Qwen · 3 overlap examples](matched-first.jsonl) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |
| [Dedicated parser](design.py) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |

**812 fewer input tokens per question.** Two Worlds used 17,266 serialized prompt tokens for the 72 questions. Qwen with [three in-domain demonstrations](matched.json) used 75,730 and tied on accuracy. The [mixed demonstration control](../data/examples.json) used 76,666. [Per-question counts](tokens.csv) measure input length only, before caching. They do not imply equal reductions in compute, cost or latency. The adapter adds weights and a training cost. A dedicated parser solves this fixed grammar without inference.

**One high-consequence wording change.** For Miami, ten drivers had a top-ten grid slot, 13 of 20 logged the full distance. The overlap must be at least three. The mixed prompt turned “fewer than three” into “at least three” and approved the impossible claim. The adapter and the in-domain prompt rejected it. Look for `gp-06-1`.

## Would another run work?

[Separate exploratory plan](Repeat-plan.md) · [Training configurations](https://sreenathmenon.com/two-worlds/field-check.html#repeats) · [Weight digests](repeats.json)

| Reader | Complete races /24 | Exact /72 | Correct /72 | Invalid | Valid approvals /24 | Unsupported approvals /48 | Correct holds /24 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Adaption rerun 1](repeat1-first.jsonl) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |
| [Adaption rerun 2](repeat2-first.jsonl) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |
| [Colab seed 17121](repeat17121-first.jsonl) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |
| [Colab seed 17122](repeat17122-first.jsonl) | 24 | 72 | 72 | 0 | 24 | 0 | 24 |

These checkpoints share the original training set. Two were exported from Adaption and two were independently trained with fixed Colab seeds. Hyperparameters and infrastructure vary. None replaced the release. Outputs from all four are included. Their private weights are not required to verify these scores.

## How the sources were checked

The [locked design](Protocol.md) builds three constructed headlines per race from [Jolpica F1](https://github.com/jolpica/jolpica-f1) data. Source retrieval and [the frozen snapshot](season.json) use driver ID to find the overlap. A second pass joins car numbers across official starting grids and results. The four counts agree on 23 of 24 races. All 24 are included. Public pretraining exposure is unknown. The prompts use recurrent patterns, so this is a test of task transfer on a specific format. It is not a test of general reporting ability.

**Las Vegas.** The [official result](https://www.formula1.com/en/results/2025/races/1274/las-vegas/race-result) has blank lap fields for two disqualified drivers. [Jolpica](https://api.jolpi.ca/ergast/f1/2025/22/results.json) records 50 laps for each. We kept the original definition. If only explicit full-distance entries in the official result count, 15 becomes 13, the overlap changes from nine to seven and the lower bound from five to three. In that sensitivity check “fewer than five” becomes unresolved. “Fewer than nine” remains unresolved from the totals and flips from false to true in the records. “At most ten” still follows. No alternative answers enter the model scores.

## Reproduce

From the repository root with Python 3.12 or later, run the offline checks below. They need no network, GPU or third-party packages.

```sh
python3 -BS grid/replay.py
python3 -BS grid/stability.py
python3 -BS grid/stronger.py
```

The first verifies the frozen inputs, independently enumerates the possible intersections, checks every raw output and verifies the rendered page against the records. The other scripts reproduce the separate 335-question stability and earlier rules analyses. The original run scripts are archived in [original](original) to check their hashes. Those refer to the original machine's directory layout. Use the commands here for a clean checkout.

Optional network checks run `python3 grid/design.py` for all 479 record digests and `python3 grid/crosscheck.py` for the 48 official pages. Source revisions or HTML changes can break a live check while the offline replay remains intact.

For fresh inference, use Apple silicon, Python 3.12, the pinned MLX packages and enough space for the base model. The example below uses a new output folder outside the checkout. Repeat with `plain`, `three` or `matched` and another new folder for each. Runtime differences can affect generation.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r newsroom/requirements-mlx.txt
.venv/bin/python newsroom/fetch_model.py base
curl -fL https://huggingface.co/sreenathmmenon/Two-Worlds-Qwen3.5-4B/resolve/4c8b7e33238fc7bd6af11c021c3c9deb9e4cc733/adapter_model.safetensors -o newsroom/specialist77/adapter_model.safetensors
.venv/bin/python grid/tokens.py
.venv/bin/python grid/generate.py specialist ../race-reader-run
```

[Verified Colab T4 demonstration](https://colab.research.google.com/github/sreenathmmenon/two-worlds/blob/main/Two-Worlds-Live.ipynb) · [All earlier comparisons](../README.md)
