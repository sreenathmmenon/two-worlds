# Editorial prose experiment · D

**Selection decision** — Keep C as the translator. This alternative was trained to write a short note for an editor. It is absent from the live product.

The [official chart](Platform.png) shows 25% adapted and 75% base on the platform's dataset preference comparison, rounded to whole percentages. The platform dashboard displayed 25.2%. Those are two presentations of the same measure. The training task differs from C's structured translations, so the charts do not form a direct head-to-head comparison of the two adapters.

The [training file](../Two-Worlds-Editorial-Notes.csv) contains 1,069 original audit examples converted to notes using [a deterministic renderer](../briefs.py). Each answer includes a verdict, the arithmetic or an ambiguity example, a request for any needed facts and a proposed wording. AutoScientist completed three epochs of supervised LoRA training on Qwen3.5-4B, rank 64, alpha 128, dropout 0.05, 6% warmup, learning rate 0.0001 and cosine schedule.

## Separate local test

The [protocol](Protocol.md) selects 12 groups of three from an existing test set. It scores the first verdict only. The baseline outputs are included for inspection.

| Model | First verdict correct / 36 | Complete triples / 12 | False approvals | Invalid labels |
|---|---:|---:|---:|---:|
| Plain 4B | 15 | 0 | 5 | 0 |
| 4B with three examples | 25 | 2 | 2 | 0 |
| Editorial D | Unavailable | Unavailable | Unavailable | Unavailable |

The browser blocked the local export of the editorial checkpoint. There are no local D predictions, and the chart cannot substitute for these 36 results. Neither baseline measures the correctness of the rationale. The 36 questions here are separate from the 36 new denominator cases.

Run `python3 newsroom/editorial_eval.py` to check the prompt selection, lock and available first-label results. Full raw [plain](plain.jsonl) and [prompted](three.jsonl) responses are included.
