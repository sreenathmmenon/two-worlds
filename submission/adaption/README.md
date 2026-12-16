---
base_model: Qwen/Qwen3.5-4B
library_name: peft
pipeline_tag: text-generation
language:
  - en
tags:
  - lora
  - numerical-reasoning
  - fact-checking
---

# Two Worlds A · Adaption numerical claim auditor

A small editorial tool for a deceptively hard question. If the share of returning readers rose, did more people return? A larger share can arise from a smaller readership. The auditor is trained to show two possible sets of counts when the supplied evidence cannot settle a claim.

## Use

Download all files together. The adapter needs the pinned public base on first use and a CUDA GPU. Use Python 3.11+ with a compatible PyTorch build. Reproduction used Python 3.13, Transformers 5.24.1, PEFT 0.22.0 and PyTorch 2.14.1 on Colab. Run in this directory.

```sh
python -m pip install -r requirements.txt
python infer.py --evidence 'The returning reader share rose from 20% to 30%. Both readership totals are unavailable.' --claim 'More readers returned.'
```

Use the supplied loader. The original export names togethercomputer/Qwen3.5-4B and includes a language_model namespace. For evaluation we loaded the text backbone of [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a). The loader checks file digests, matches all 256 adapter tensors, checks shapes and finite values, then compares each copied tensor at its destination precision. Do not disable Python assertions. No base weights are included.

Give one short English evidence excerpt and a single claim. Treat rates as exact. For overlap claims supply the layout switch, for example `--layout '[both, chess only, rowing only, neither].'` The output is a proposed JSON audit with check, missing, worlds, verdict and rewrite. Verify the facts and arithmetic with an editor before using the wording. The model can produce invalid or numerically impossible answers.

## Training

We wrote 2,100 examples for this project. Linked questions change one assumption about a count, a unit or an overlap. The dataset contains 300 short labels, 900 structured answers and 900 editorial answers. Adaptive Data and Visualize helped diagnose changes introduced by rewriting. We selected original prompts and completions. AutoScientist selected supervised LoRA on Qwen3.5-4B with rank 64, alpha 128, dropout 0.05, three epochs, learning rate 0.0001, warmup fraction 0.06 and weight decay 0.05. The platform did not expose the training commit. All reported comparisons pin the same public inference revision.

## Results

In a blind, synthetic, no-tool test of 100 groups, each group requires all three related verdicts to be correct. Every condition uses greedy decoding with thinking disabled. Invalid responses count as errors.

| Condition | Correct labels | Complete groups | Incorrect approvals among 200 unsupported claims |
|---|---:|---:|---:|
| Base | 156/300 | 0/100 | 74 |
| Base with three demonstrations | 173/300 | 6/100 | 56 |
| Adaption adapter | 213/300 | 30/100 | 48 |

In a separate structured task on 90 of those examples the adapter supplied 85 correct verdicts in valid JSON and 18 valid two-world proofs on 30 ambiguous cases. A three-example baseline gave 75 correct verdicts and 6 valid proofs. On the platform’s separate preference chart the base led 54% to 46%. These measures answer different questions.

This model cannot retrieve sources or establish causality. Rounded survey results, sampling uncertainty, changed definitions and conflicting sources require human review. It is unsuitable for unsupervised approval. The companion Colab adapter has a different task and training history. Its results do not describe these weights.
