# The uninsured rate and the number of people

This is a prospective test on external data, designed and scored by the Two Worlds team. The checkpoint, prompts, reference programs, scorer and evaluation method are fixed before inference. No tuning or choice among runs. This tests transfer to an unused publisher and topic. It does not establish that the underlying base model never saw Census material.

## Sampling

Use Appendix Table 2 on [page 8 of the US Census Bureau brief](https://www2.census.gov/library/publications/2025/demo/acsbr-024.pdf#page=8), 2023 and 2024 American Community Survey one-year estimates. The population is civilian and noninstitutionalized. Include every jurisdiction in order, from Alabama through Wyoming including D.C. Omit only the national aggregate. PDF SHA-256 is `7d20e734b8802d9a2e07c003a5c1841f9b448e5339182ca3f3bcbd247e27e292`.

The published columns are rounded. Evaluate arithmetic on the displayed rates only. The official difference is calculated before rounding and may disagree with display subtraction. Never grade that discrepancy as a publisher error. Do not infer statistical significance, the true rate or actual numbers of uninsured residents.

## Design

Each jurisdiction yields three original drafts from one evidence passage. The underlying rates are externally published. The prompts and headlines are constructed here. The 51 jurisdictions also appeared in earlier labor studies. No human editorial outcomes are measured.

* A count assertion omits totals. Both rates are positive. Require two possible populations preserving the rates with opposite count comparisons.
* A percentage-point draft and a relative-percent draft use strict thresholds. Alternate which is supported by table order, with thresholds near half and one and a half times the absolute displayed change. For the one tied pair use an equality and a strict increase. The exact rules and three wording styles are in [the generator](../acs_score.py).
* Verify every label and count witness using a second arithmetic implementation. Report overlap with the released training pairs. Never exclude a case based on output. Shuffle by the SHA-256 hash of the identifier before batching.

## Measurement

Primary outcome is exact recovery of every program field on first response, out of 153. Also count correct verdicts, invalid responses as misses, approvals of false or unresolved claims, supported claims recognized, exact ambiguity proofs and jurisdictions with all three verdicts correct. Report the plain and three-example base alongside C. Compare verdict gains at the jurisdiction level with a paired bootstrap of whole triples (10,000 draws, seed 20261217). This describes variation within the exercise, with shared templates and a single publication. It is not a population confidence guarantee.

Same Qwen3.5-4B MLX four-bit base, chat template, schema, greedy decoding, batches of six, limit 160 tokens and arithmetic checker. Disable thinking. No retries, direction repair, type review or model selection. Only inference prompts go to the models. The runner rejects changed inputs. Output files are separate from this lock.
