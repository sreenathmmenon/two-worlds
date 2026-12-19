# Where a simple parser works

If a table has a predictable order and a fixed vocabulary, start with a parser. The more interesting test for Two Worlds is what happens when readers change the phrasing or supply new evidence.

I wrote a [format-aware parser](format_rules.py) after inspecting examples. It sees only evidence and claim text. It recognizes two percentages, selected direction words, certain comma-separated totals and explicit comparisons. It cannot represent every question in this project. It has no intersection grammar and does not attempt a general understanding of dates or prose.

The table shows **exact field matches on first responses**. An unsupported format or malformed reading is a miss. This is a retrospective check on saved answers. It does not establish which approach is universally better. Suites share formats and sometimes sources. Do not pool the rows.

| Exercise | Questions | Two Worlds | Format parser |
|---|---:|---:|---:|
| Census | 153 | 105 | 152 |
| BLS hidden totals | 51 | 38 | 26 |
| Count proofs | 100 | 96 | 80 |
| Original synthetic comparison | 204 | 200 | 45 |
| Signed changes | 120 | 40 | 9 |
| Renewable electricity | 48 | 14 | 10 |
| BLS follow-up | 51 | 40 | 51 |
| New synthetic formats | 60 | 28 | 31 |
| [Evidence switches](newsroom/switch36/Protocol.md) | 36 | 33 | 7 |
| [Transfer](newsroom/transfer84/Protocol.md) | 84 | 74 | 24 |
| [US and Canada](field-check.csv), including Census and BLS follow-up | 335 | 269 | 334 |
| [UK, Australia, Eurostat](external/Protocol.md) | 136 | 134 | 136 |

In the switch exercise each fictional brief keeps the claim and rates fixed. Supplying different totals can support or contradict the claim. Hiding them can make the claim undecidable. The trained model read 33 of 36 combinations exactly. A rules author could extend the parser to handle more of these layouts. Conversely, the 136-question study by itself gives no reason to replace a parser serving that exact format.

## What happens with a stronger parser?

The baseline above predates a sensitivity check. Adding direction words, chronological totals, table parsing and one date-order construction raised the parser from **7 to 36** on the 36 evidence switches and from **24 to 84** on the 84 transfer cases. These are retrospective changes made with knowledge of the formats. The released model still gets 33 and 74. The first parser’s advantage or disadvantage depends on the grammar we chose.

A separate [season challenge](grid/README.md) specifies a dedicated parser before model inference. It matches the trained reader and the strongest task-specific prompt on all 72 questions. For one predictable feed, rules are a practical option. For mixed inputs, inspect the reader’s extracted comparison before relying on the arithmetic.

Run `python3 -BS grid/stronger.py` from the repository root for the original and extended parser counts. No changes were made to inference or the checker.

Run `python3 -BS format_check.py` from the repository root with Python 3.12 or later. It uses the [stored records](newsroom/precision/final-receipts.json) and the two linked CSVs. The parser is evaluation code only. It never supplies model predictions or changes an editorial verdict.
