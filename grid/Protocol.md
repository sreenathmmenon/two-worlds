# Can a race summary prove a headline?

**Fixed before inference.** All 24 races in the 2025 Formula One season. A new test of the released reader's ability to extract set intersections. No new weights, examples in the specialist prompt, retries, review or selection of best responses.

## Source and blind spot

Download the [Jolpica F1 2025 race results](https://api.jolpi.ca/ergast/f1/2025/results.json?limit=100) in 100-row pages. [API documentation](https://github.com/jolpica/jolpica-f1/tree/main/docs) · [Official schedule and results](https://www.formula1.com/en/results/2025/races). The snapshot contains 479 driver-race records. For each race the population is all drivers listed by the API, including non-finishers. Group A has a recorded grid value of 1–10. Group B recorded as many laps as the race maximum, including the winner. Only counts and race name appear in the evidence. The hidden intersection comes from matching the two columns on driver ID within the race. The data are public and pretraining exposure is unknown.

The test evaluates the inference permitted by the two counts. A headline can be true in the records but impossible to establish from the totals. We inspected the source and identified Australia and Saudi Arabia as a natural contrast before generating model answers. No reader receives driver identities or the actual intersection.

## What counts

[Design](design.py) fixes four rotating evidence formats and three constructed claims per race. Every race has one supported, one contradicted and one underdetermined claim. Test whether all feasible intersections satisfy the headline, none satisfy it, or both outcomes are possible. Check the answer separately by enumerating feasible integers. Conditions repeat across races. These are 24 groups, not 72 independent stories. The headlines were written for this exercise. No production use or independent human ratings are implied.

Primary outcome is **all three verdicts correct together** per race, out of 24. Secondary measures are correct decisions and exact six-field programs out of 72, valid approvals out of 24, unsupported approvals out of 48, correct uncertainty out of 24 and invalid responses. Every invalid is a miss. Keep all rows, including ties and losses. No pooling with earlier suites.

## Comparators

Use Qwen3.5-4B on the existing four-bit MLX base. Compare plain Qwen, the project's three mixed examples, three overlap examples from the training file (first different population of each verdict), and the unchanged released LoRA with no demonstrations. All use the same schema, greedy decoding, thinking off, batch size 12, maximum 160 tokens, and the same arithmetic checker. The program ID is never in the prompt. The adapter SHA-256 is `d487227bce74abf34c9bec69ceff91d98fe1152754aa8811514bec636475e8ae`.

Also test a purpose-built deterministic parser with access to the grammar. It matches all 204 overlap training rows and all 72 constructed inputs before inference. This is the fixed-format ceiling. The practical question is how close adaptation comes without adding that grammar to the model. The test does not establish superiority over rules. New population sizes are disjoint from training. All test scores will be reported.
