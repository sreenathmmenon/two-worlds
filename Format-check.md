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

Run `python3 -BS format_check.py` from the repository root with Python 3.12 or later. It uses the [stored records](newsroom/precision/final-receipts.json) and the two linked CSVs. The parser is evaluation code only. It never supplies model predictions or changes an editorial verdict.
