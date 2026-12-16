# Two Worlds

**Can we print that headline?** The return rate rose from 20% to 25%. A reporter says more orders came back. With 100 orders each month, returns rose from 20 to 25. With 100 orders followed by 60, returns fell from 20 to 15. Both possibilities fit the same rates. Ask for the two order totals. Until then the defensible sentence is “The return rate rose by five percentage points.”

This example is illustrative and excluded from scoring. Open [the evidence desk](<Two Worlds.html>) locally for actual development predictions. It needs no network connection. It displays short model verdicts alongside separately generated reference calculations and rewrites.

## What to inspect

| File | Purpose |
| --- | --- |
| [Training CSV](data/editorial/TwoWorlds-Editorial.csv) | The only file used in the Adaptive Data job. Exactly two columns, prompt and completion. |
| [Row manifest](data/editorial/audit.jsonl) | Each line corresponds to the same numbered CSV row after the header. Facts, groups, operations and reference answers stay off the training interface. The CSV adds editorial wording to the base reference. |
| [Training checks](evidence/editorial.json) | Artifact digest, output modes, verdict counts and witness count. |
| [Blind manifest](evidence/blind.json) | Checksums of final prompts, references, scoring code and training file. |
| [Colab notebook](<notebooks/Two Worlds - Development controls.ipynb>) | The 180 development inputs and three demonstrations from training. No development answer key or blind cases. |
| [Raw outputs](results/dev) | Unedited label generations from the pinned base and their configuration files. |
| [Platform run](RUN.md) | Historical training notes. |

## Dataset design

These are original, synthetic English examples with exact figures. Populations are positive integers. No confidential communications, third-party training records or competitor answers were used. This task excludes rounding, causal inference and outside fact retrieval.

* **SUPPORTED** means every interpretation consistent with the facts satisfies the draft.
* **CONTRADICTED** means no consistent interpretation satisfies it.
* **INSUFFICIENT** means both outcomes are feasible. Every such training example has a checked true world followed by a false world in the sidecar. Short examples emit only the label.

| Partition | Rate and count | Percentage units | Overlap | Total |
| --- | ---: | ---: | ---: | ---: |
| Training | 1,500 | 360 | 240 | 2,100 |
| Development | 108 | 36 | 36 | 180 |
| Final blind | 180 | 72 | 48 | 300 |

Each triple has one of each verdict. For rates and counts, vary a total while keeping the claim fixed. For units, change the quantity the sentence refers to. For survey overlap, vary the proposed bound. Some rows with missing totals still admit a decision because of zero rates, minimum integer counts or a known ratio. The training release contains 300 label-only, 900 structured and 900 editorial answers. The 600 added ratio-family rows include 400 with a specified ratio and 200 without. The ratio family is training enrichment. There is no separate blind claim about ratio generalization.

The first 1,500 training rows are a precursor version, retained in data/train for reproducibility. They are included with formatting changes in the 2,100, and must never be added a second time. The earlier data/holdout directory is also superseded. Use **data/blind** for final inference. Its 100 groups include 80 generated groups and 20 separately written fictional scenarios. A second pass excluded 13 groups with repeated, reversed or zero-variant numerical signatures and replaced seven more for language diversity. Both the training data and the development set are checked against the final blind set using unordered pairs of percentages or survey size and unordered marginals. Development can share individual rates, zero-rate variants and reversed pairs with training. It serves model selection only.

## Reproduce locally

Run from the project root with Python 3.11 or later. The math, scoring, tests and report use only the standard library. The GPU notebook additionally needs PyTorch, Accelerate and Transformers. Use the stored manifests to check the original files before regenerating anything.

```sh
python3 -m unittest discover -s tests -v
python3 -m twoworlds.score dev short results/dev/plain-short.jsonl
python3 -m twoworlds.score dev short results/dev/three-short.jsonl --baseline results/dev/plain-short.jsonl
python3 -m twoworlds.report
```

To rebuild in a separate copy, run the following in order. Rebuilding overwrites local artifacts and manifests.

```sh
python3 -m twoworlds.build
python3 -m twoworlds.verify
python3 -m twoworlds.editorial
python3 -m twoworlds.seal
python3 scripts/notebook.py
python3 -m unittest discover -s tests -v
```

The standard verifier recomputes survey bounds by enumerating valid joint tables, checks rate divisibility with integer arithmetic, verifies relative changes by cross multiplication and checks supplied totals. The additional ratio verifier compares exact rational multipliers. The generated scaffold and validator share the fact representation. A formula test cannot certify every English paraphrase or editorial judgment. These are controlled exercises, not measured newsroom performance.

## Evaluation contract

Keep prompt files apart from answer files. The inference process reads only inputs.jsonl and any training demonstrations. For the blind test, move only data/blind/inputs.jsonl to the evaluation runtime after model selection. Keep the blind reference, report and project folder private. Do not combine runs or train on predictions.

Use the same tokenizer, decoding configuration and direct instruction for base and adapter. The stronger prompt condition inserts exactly one training demonstration per class. The plain condition and three-example condition use the same 180 development cases. All settings, examples, prompt hashes, raw outputs and checkpoint revision are recorded. Timing depends on the runtime. No GPU is required for scoring.

The scorer accepts JSON Lines with id and output, where output is the unedited generated string. It rejects duplicate IDs and foreign IDs. Missing predictions count as misses. Short responses must be exactly one allowed uppercase label after trimming whitespace. Audit responses must parse as a JSON object with check, missing, worlds, verdict and rewrite. Counts use [earlier population, later population, earlier count, later count]. Surveys use [both, first only, second only, neither]. Alternative feasible integer witnesses are accepted. A valid pair must demonstrate both truth values in order and retain all disclosed quantities. The scorer checks structure and arithmetic. Evaluate the factual accuracy of prose separately.

Primary metric is the number of fully correct triples among 100 blind groups. Report row accuracy, false approvals among the 200 unsupported drafts, missed approvals among the 100 true drafts, and valid opposing proofs among the 100 unresolved drafts. Compare models on identical cases with a paired 10,000-draw bootstrap by source. Record gains and regressions. An interval spanning zero is inconclusive. Report the 20 separately written groups independently. Check the actual exported weights before reporting any adaptation gain.

## Paired comparison and proof diagnostics

[Results and limitations](Evaluation.md) • [Development inspector](<Two Worlds.html>) • [Run history](RUN.md)

The final development logs are the original GPU exports. The output-only recovery is retained separately under evidence/recovered. The original and recovered outputs were checked by ordered ID. The private archive is saved in Downloads with the filename recorded in [the adapter manifest](evidence/adapter.json). Keep the weights, executed notebooks and all blind data out of public repositories.

The second-stage evaluation notebooks are named Two Worlds - dev checkpoint and Two Worlds - blind checkpoint. The latter runs the two short controls before applying the adapter. Upload only the exact exported archive and, for the detailed pass, notebooks/audit-sample.json to session storage. The archive has a .tgz suffix but uses Zstandard compression. The loaded tensors are checked individually against the extracted Safetensors file. Each batch is decoded from fresh chat prompts.

Reproduce the local paired comparisons from the original logs with the following commands.

```sh
python3 -m twoworlds.compare dev
python3 -m twoworlds.compare blind
python3 -m scripts.summary
python3 -m scripts.audit_report
python3 -m twoworlds.report
python3 -c 'from twoworlds.report import build; build("blind")'
```

The proof diagnostic samples 30 triples by a deterministic hash recorded in evidence/audit-selection.json. It uses a 320-token generation cap for all three systems. Only the prompted condition gets demonstrations. Correctness of the two worlds is scored independently of explanatory prose. The original frozen short-verdict protocol remains the primary metric.
