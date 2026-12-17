# From a headline to a testable claim

[Explore the latest ten-study review](https://sreenathmenon.com/two-worlds/review.html) · [Methods, source data and reproduction](https://github.com/sreenathmmenon/two-worlds/blob/main/Review.md)

A library reports that returning readers rose from 20% to 30% of readership. Hold the sentence “More readers returned” fixed. Change only the available totals.

| Earlier and later totals | Earlier and later counts | Decision |
|---|---|---|
| 500 and 500 | 100 and 150 | Supported |
| 1,000 and 500 | 200 and 150 | Contradicted |
| Both missing | Both preceding rows fit | Insufficient |

A shortcut that always withholds judgment on missing totals will fail. When the earlier share is zero and the later share is positive, the later count must be greater for any compatible positive whole populations. The zero-rate pairs test this directly.

## Released specialist

The [1,069 training pairs](newsroom/Two-Worlds-Translator.csv) contain a prompt and its verified structured answer. The specialist learned to extract fields. A shared arithmetic checker evaluates the translated claims. The 204 synthetic questions were excluded from training and reused during development.

The [first state study](newsroom/bls51/Protocol.md) asks for two possible outcomes when totals are missing. The [later study](newsroom/forward51/Protocol.md) tests 17 supported, 17 contradicted and 17 undecidable claims. Both use published rates as exact inputs for arithmetic exercises.

## An unused publisher

[Appendix Table 2](https://www2.census.gov/library/publications/2025/demo/acsbr-024.pdf#page=8) in the US Census Bureau brief supplies the displayed uninsured shares for 2023 and 2024. We kept all 51 state and D.C. rows in order, left out the national aggregate and checked the transcription against a second PDF extraction. The [source CSV](newsroom/acs/source.csv) also retains the separately published change. The [pre-run commit](https://github.com/sreenathmmenon/two-worlds/commit/d628847308a76370854b9e5d38e12de06dd66fb7) contains the program, source digest, shuffled prompts, references and lock. Each of 153 constructed draft claims has a label checked by a second implementation. None of these 51 pairs matched the training data in either order. The published sentences were not used as test headlines.

The survey uses unrounded estimates to calculate changes. In 15 rows subtraction of the displayed estimates produces a different number. [A separate arithmetic check](newsroom/acs_rounding.py) finds possible underlying values for all 51 rows. They are illustrative, and they cannot be used to reconstruct confidential survey data.

## Earlier records

| File | Rows | Role |
|---|---:|---|
| prior/data/editorial/TwoWorlds-Editorial.csv | 2,100 | Original prompts and completions selected on Adaption |
| prior/data/blind/records.jsonl | 300 | First study, including 60 separately worded synthetic items |
| data/TwoWorlds-Proof.csv | 2,520 | Original prompts and completions used in the Colab follow-up |
| data/TwoWorlds-Editor.csv | 2,520 | Alternate instruction spelling tried for service compatibility. No successful weights |
| data/gold.jsonl | 204 | Frozen second study, 60 triples and 12 pairs |
| data/sources.jsonl | 36 | Twelve published rate pairs with three constructed questions per pair |
| data/bridge.jsonl | 48 | Answerable numeric comparisons in 24 pairs |
| data/desk.jsonl | 36 | Exploratory editorial stress test, 8 count and 4 intersection groups |

Each second-study JSONL row links one question ID and group to a passage, claim, typed reference, checked answer and mode-specific inputs. Only the mode-specific prompts and designated demonstrations go into benchmark inference. The test notebooks keep the answer keys outside the inference process. The training notebook includes its own training targets.

## Checks and assumptions

The original generator works backwards from arithmetic constraints. A second implementation verifies the targets. The frozen second study uses exact rational arithmetic. A valid unresolved answer needs two possible populations in the prescribed order, one making the claim true and one making it false. In a survey the four cells are both, first only, second only and neither. The intersection lies from max(0, a + b − n) through min(a, b). Counts must be integers and preserve known totals. Comparisons distinguish percentages from percentage points.

We checked each second-study test signature against its training set and the first study's training, development and blind sets. For the 204 cases, no prior signatures matched. Signatures sort a pair of percentages or the two survey margins within a population, so reversing them does not avoid detection. The two training sets share 59 signatures. They are related experiments. Repeated themes and grammar can make these benchmarks easier than application to unfamiliar prose. The two CSV versions for the second study are alternatives and should never be concatenated.

The first study used [Adaptive Data](https://adaptionlabs.ai/) and the Visualize analysis of decisions before and after rewriting. Of 1,676 comparable pairs, 55 changed verdict, 35 from insufficient to contradicted. Another 424 pairs had no unambiguous comparison. We used the original answers. A data-quality rating by itself cannot verify a proof.

## Public numbers

Nine series from [ONS, Housing, England and Wales, Census 2021](https://www.ons.gov.uk/peoplepopulationandcommunity/housing/bulletins/housingenglandandwales/census2021) and three from [Pew Research Center, Teens, Social Media and Technology 2023, page 3](https://www.pewresearch.org/internet/wp-content/uploads/sites/9/2023/12/PI_2023.12.11-Teens-Social-Media-Tech_FINAL.pdf#page=3) supply displayed percentages. Attribution and URLs are stored with the questions. The questions are original. The exercises omit totals and take displayed rates as exact. They measure reasoning on supplied values. They do not assess the reports or account for sampling error. Twelve of the 24 binary pairs reuse these rates. Do not pool the two sets.

[Eurostat’s online shopping report](https://ec.europa.eu/eurostat/en/web/products-eurostat-news/w/ddn-20250220-3) motivates a rounding illustration in the demo. The underlying rates shown in the two hypothetical examples were constructed for the illustration. They are outside the model tests.

The synthetic material describes fictional situations. No email, personal records or private source documents are used in training. Source publications retain their own terms. See NOTICE.
