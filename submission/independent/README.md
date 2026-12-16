---
base_model: Qwen/Qwen3.5-4B
library_name: peft
pipeline_tag: text-generation
language:
  - en
tags:
  - lora
  - numerical-reasoning
  - structured-output
---

# Two Worlds · Claim translator and exact checker

This companion adapter reads a short English passage and a proposed claim. It extracts the quantity, figures, totals, comparison and threshold. Python checks the interpretation and, when appropriate, constructs two concrete alternatives with opposite conclusions. The result is conditional on the extraction being faithful.

## Run

Use Python 3.11+ and a CUDA GPU supporting BF16. An L4 was used for training and the initial loader test. The first run retrieves the text model from the [pinned public base](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a). Run these commands in the downloaded directory.

```sh
python infer.py --verify-only
python -m pip install -r requirements.txt
python infer.py --evidence 'The share of returning readers rose from 20% to 30%. Both readership totals are unavailable.' --claim 'More readers returned.'
```

The recorded reload test returned INSUFFICIENT. With 100 readers in both periods, the returning counts are 20 and 30. With 1,000 readers earlier and 100 later, they are 200 and 30. Both examples preserve the percentages. The same headline was supported at totals of 500 and 500, and contradicted at totals of 1,000 and 500.

## Training history

This is an independent Colab run on NVIDIA L4. The original data went through Adaption Adaptive Data. AutoScientist failed to produce a usable second adapter. The working Adaption model is a separate release candidate.

The 2,520-row synthetic corpus contains 800 groups of three and 60 zero-rate pairs. It includes 1,069 translations, 1,069 audits and 382 single labels. We trained LoRA rank 16, alpha 32, dropout zero for three epochs, masking the prompt tokens. AdamW used learning rate 0.0001, weight decay 0.01, a cosine schedule with 15 warmup steps, effective batch up to 32 and seed 20261215. The final model followed 237 optimizer steps. Training and file hashes are recorded in recipe.json and infer.py.

## Measurement and limits

On 204 fresh synthetic claims the model recovered every required field on all 204. With the same checker, the base and three-example base got 33 and 73 verdicts correct. The companion system got 204, solved all 60 complete groups and gave valid opposing examples on all 60 unresolved questions. Without that checker its direct structured verdict score was 187/204 with 19/60 valid proofs. A matched L4 translation replay gave 32, 73 and 204 correct respectively. The replay uses the same prompts.

Only four types are supported. Use integer population counts, percentage-point changes, relative changes from a nonzero base and two-set intersections. The frozen test shares the task design and language patterns of training. Displayed rates are treated as exact. A valid type and a correct calculation cannot guarantee that the language model understood the question. Check every extracted field and request original data when the publication rounds figures. Do not use this system for automatic publication, fact retrieval or judgments about causation.
