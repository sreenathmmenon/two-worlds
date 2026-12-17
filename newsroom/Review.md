# Two Worlds for the numbers desk

[Explore the latest ten-study review](https://sreenathmenon.com/two-worlds/review.html) · [Methods, source data and reproduction](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

## Start with the released model

[Try the investigation](https://sreenathmenon.com/two-worlds/) to inspect recorded responses without downloading a model. For a fresh claim, download the [specialist adapter and inference code](https://huggingface.co/sreenathmmenon/Two-Worlds-Qwen3.5-4B) and follow its model card. Run `python3 -S verify_results.py` from the [source repository](https://github.com/sreenathmmenon/two-worlds) with Python 3.12 or newer to reproduce the published scores offline.

## External-source study

Open [the Census results](acs/Results.md) to compare field accuracy, verdicts, complete groups and false approvals. Inspect the [pre-run lock](acs/lock.json) and [all 459 first-response decisions](acs/decisions.csv). The separate review comparison used the existing loader and identical retry triggers for all three systems.

## Earlier multi-model desk

This local research setup also requires the original auditor checkpoint. The public specialist download alone runs the standalone instructions above.

On the configured Apple Silicon Mac, open **Open Two Worlds.command**. Keep its terminal open and use the address it prints, `http://127.0.0.1:8746/`. Stop the server with Control-C in the terminal. This launcher serves a local address on port 8746 and loads the two Adaption adapters and an optional independent fallback into memory. It never forwards the pasted excerpt to an external API. Downloaded receipts include the pasted text, both raw generations, the interpreted fields, the computed answer, any review flags and the loaded adapter hashes.

Choose Census. Ask whether fewer households owned homes. Reveal the actual counts **after** the proof. The [census release](https://www.ons.gov.uk/peoplepopulationandcommunity/housing/bulletins/housingenglandandwales/census2021) gives the rounded totals for England and Wales. Choose Unit trap to contrast a fall of 1.8 percentage points with about 2.8% relative to the initial share. Library tests the decision with both totals present. A decline tests a strict signed comparison.

The desk handles one population share at two times. Enter the earlier rate first, include percent signs, and make a single claim. The exactness switch declares an arithmetic assumption. It does not remove real measurement uncertainty. Missing evidence, rounding, causal claims, unsupported formats and interpretation errors require an editor. Agreement between two related models can still be wrong. Review release suitability yourself. The offline calculator and the [85-second film](<../film/Two Worlds.mp4>) work without model downloads.

## Reproduce on another machine

The portable evidence archive omits model weights. For fresh inference, put the original Adaption files in `submission/adaption`, the Adaption translator weights in `newsroom/specialist77`, and the independent adapter in `submission/independent` for the fallback and earlier experiments. Use macOS on Apple Silicon with uv, curl, Python 3.12 and room for the 3 GB pinned [MLX backbone](https://huggingface.co/mlx-community/Qwen3.5-4B-4bit/tree/0e7ffd5c629ef7719d4cbc04069232580bfa9d9c), weights and environment. Run the launcher. It verifies the download and the loader checks each adapter hash plus all 256 tensor names and shapes before use. This interactive application uses 4-bit inference. Results can differ from the accelerator evaluation.

For score reproduction, use Python 3.12 or newer, with assertions enabled, from the directory above newsroom. No GPU is needed for the following commands.

```sh
python3 newsroom/benchmark.py
python3 newsroom/challenge.py
python3 newsroom/test_newsroom.py
python3 newsroom/guard_test.py
python3 newsroom/score_field.py
python3 newsroom/check_direction.py
python3 newsroom/backup_score.py
python3 newsroom/explorer.py
python3 newsroom/field_report.py
python3 newsroom/proof_followup.py
python3 newsroom/paired_proof.py
python3 newsroom/specialist_score.py
python3 newsroom/switch_test.py
python3 newsroom/specialist_page.py
python3 newsroom/acs_score.py
python3 newsroom/acs_review_score.py
python3 newsroom/acs_rounding.py
python3 newsroom/test_external.py
```

The Field 500 notebook needs a fresh L4 or A100 and the original two adapter ZIPs. Upload the files before executing. The original run finished the plain and three-example controls before the larger ZIP upload completed. The first load attempt stopped. The companion and 9B then ran before the 4B Adaption cell, with a clean base reload for the adapter. The loader checks archive hashes and all model tensors. The notebook supplied here gives the intended order for a clean replication. The saved inference archive carries per-mode run hashes. The Drive autosave warning did not affect the session files. Do not treat notebook output persistence as verification of the results.

To regenerate the smaller Direction 120 predictions in a separate copy, move its plain.jsonl and independent.jsonl aside, then run `newsroom/.venv/bin/python newsroom/local_batch.py`. The script resumes only the two local output files. The direction rule was frozen before the 120 predictions, after seeing Field 500. The later sign-conflict check is exploratory.

## Data and limits

The rates come from World Development Indicators through the [Indicators API](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581-api-basic-call-structures). Retain the original series attribution and [World Bank data terms](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets). The [source snapshots](raw/) preserve the data used for scoring. The [claim viewer](<field500/Read the evidence.html>) shows the original values and links to the live API. Historical chart URLs in the locked source records are retained for reproducibility. Each source record identifies the indicator, country, dates, original values, API URL and snapshot checksum. The country samples and language templates were selected for controlled arithmetic exercises. Only the rates are sourced. The claims are generated and the hypothetical populations are not estimates. The two locked evaluations differ in question types, wording and precision. Do not pool their scores.

See the release LICENSE and NOTICE for the original software and specialist adapter. Base-model, library and source-data terms remain separate.


## Model identities

**A** is the 2,100-example Adaption audit model. **B** is the independent 2,520-example Colab adapter. **C** is the new Adaption specialist selected for the translation task. The live page runs A and C. If C returns an invalid translation, it retries once. A locally installed B can supply a final reading if both attempts fail. These paths are visibly flagged for review. The proof gate and the direction check are separate from the models. An invalid or conflicting reading remains in the receipt. Compare the [original A + B receipt](Census-review.json) with the [A + C receipt](specialist77/Census-receipt.json).

The [specialist comparison](<specialist77/Judge walkthrough.html>) is the main report on C. The [Field 500 browser](<field500/Read the evidence.html>) reports A on direct labels and B on translation, with an additional 9B control. The full 500 were not run through C. For the 100 count follow-up, the paired figures use A and C without the B fallback or later review rules. A verified pair requires both exact interpreted fields and arithmetic that passes an independent oracle. Cases sent for review can still have a valid conditional proof.

To regenerate GPU predictions on Apple Silicon, use a fresh working copy with weights installed. Move the model-output JSONL files out of proof100 and specialist77 while preserving all prompts and demos. Run proof_batch.py, translate_proof.py and new_model_eval.py with the local MLX Python environment, then the grading scripts above. Predictions from other hardware or versions can differ.


## New denominator experiment

The [twelve new stories](switch36/Protocol.md) concern counts only. Each has three versions, holding the headline and percentage pair fixed. The totals determine which of three verdicts applies. The questions, labels, evaluation code and model identifiers were locked before inference. The SHA-256 digest of lock.json was `17045699a2326c025ef1c52e30850df91ebb0af4f83b5a09c26610a3ed340863`. The cases were written after earlier experiments. This is an internal test with twelve distinct scenarios.

For fresh generation, use a separate copy with C installed and move only plain.jsonl, three.jsonl and specialist.jsonl out of switch36. Run `newsroom/.venv/bin/python newsroom/switch_batch.py`, then `python3 newsroom/switch_test.py`. Keep the reference copy for comparison. All scores in the walkthrough come from saved responses. The walkthrough works offline. Links to original sources require an internet connection.

## Signed comparisons

The original Adaption specialist is weaker than the three-example baseline on this task. The [fallback replay](direction120/backup.json) combines saved translations from C and independent B. The validation step uses B only when the arithmetic checker rejects C. The separately frozen direction rule then applies. This is a retrospective calculation using the saved responses. The auditor was absent, so this does not estimate live review coverage. A fallback always carries a warning on the live desk.


## Editorial alternative

[The fourth adapter, D](editorial/README.md), wrote editorial notes in prose. Adaption's on-task chart favored the base 75% to 25%. The plain and three-example baselines scored 15 and 25 correct opening labels on 36 reused prompts. The browser blocked the editorial checkpoint export, so there is no independent local result for D. It is excluded from the live desk and the translator scores.

## Editorial investigation and independent checks

[Start here](<../Start here.html>) for the 2021–22 union membership investigation. The opening national example uses Table 1. The [51-jurisdiction protocol](bls51/Protocol.md) uses Table 5, including D.C. The US Bureau of Labor Statistics supplied annual survey estimates. The claims, proof tasks and sensitivity checks are original project work. The country illustration is excluded from the test.

1. The [matched comparison](transfer84/Protocol.md) uses 48 table questions plus 36 questions based on published rates. The external numeric model ran earlier, once, on its own input format. The three MLX conditions all use the same arithmetic checker. A previous accelerator run of the prompted model got all 48 right. The later, local three-example comparison got 45.
2. The 2021–22 BLS inputs supply only two rates. Correctly refusing every claim would not prove that a model understood the numbers. Only an exact numerical program and two independently checked populations earn a point. The live demo and the offline page identify who supplied each proof.
3. The [2023–24 follow-up](forward51/Protocol.md) includes 17 outcomes in each class. Its three raw outputs share a common prompt. Field corrections shown beside them are deterministic proposals. The separate [one-retry test](second51/Protocol.md) runs each model again only if its first program is unusable.
4. The live desktop and standalone loader now try the original training instruction once when C's first program is invalid. If both fail, the desktop can use the independent adapter. It preserves first readings, marks retries for review and displays a count-field proposal when applicable. An earlier receipt shows the path before this change. Scoring scripts never overwrite the original predictions.
5. The [overlap audit](../scorecard.json) compares text pairs after trimming and case folding, and both rates without regard to order. An overlap-program signature uses the population and sorted set sizes. No normalized claim and evidence pair was shared with training. The sensitivity analysis excludes entire groups for any common numeric signature. The paired sign test uses complete groups as units. Its independence assumption may fail when examples share templates. Treat it as descriptive.

Run `python3 -S verify_results.py` from the extracted evidence directory with Python 3.12 or newer. It recomputes scores without model downloads or changes to your copy. To regenerate the latest outputs, work in a separate copy, install the specialist weights as described above, and retain all lock files. Move the generated model JSONL files aside in transfer84, bls51, retry, forward51 and second51 only. In your configured MLX environment run transfer_batch.py, bls_batch.py, retry_batch.py, forward_batch.py and second_batch.py from newsroom, in that order. The 55-case retry uses the saved first-pass failures. For a clean test of new runs, keep the original archive side by side. Benchmark locks verify the inputs. They cannot guarantee bitwise agreement on different hardware.
