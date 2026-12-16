# Two Worlds · 90 seconds at the judges’ table

**Open [the investigation](<../Start here.html>) in a browser.** The opening illustration needs no login or model download. The figures describe published estimates. Each comparison credits the first response unless the label explicitly says review or retry.

| Time | Screen | Narration |
|---|---|---|
| 0–12s | National membership rate | “The union membership rate fell from 10.3% to 10.1%. Would you print ‘Fewer workers belonged to a union’? Take a vote.” |
| 12–24s | Switch 10,000 to 11,000 | “The same rates allow 1,030 members to turn into 1,010 or 1,111. Only the size of the workforce changed.” |
| 24–32s | Reveal the published counts | “In the actual BLS release, the estimate rose by 273,000. That’s what a missing denominator can hide.” |
| 32–48s | Connecticut, then Oklahoma | “We withheld the counts across 50 states and D.C. Connecticut’s rate fell while the count rose. Even after supplying Oklahoma’s totals, the rounding ranges overlap. The editor still needs the source counts.” |
| 48–65s | Compare raw readings | “The 4B model I trained on Adaption converts the draft to a mathematical claim. One shared checker demands two examples with opposite outcomes. With the original responses, the specialist earned 38 proofs, versus 14 with three examples and zero for the base.” |
| 65–78s | Results and later release | “The first table only tests missing information. The second test gives equal weight to true, false and undecidable claims. On 51 fresh claims C got 42 correct, with nine unusable answers. The prompted and plain models got 24 and 14. C made zero false approvals.” |
| 78–90s | Open the specialist errors filter and select Indiana | “The model swapped these two rates. The label still happened to be correct. We scored the proof as wrong. Every original answer is available, and one local command reproduces the scores.” |

## The follow-up demonstration

Open the **later publication** section. Point out the nine unusable first readings. With one retry for any rejected answer and identical field checks for every model, the specialist system recovered 51 of 51 decisions with exact inputs. The prompted and plain baselines got 28 and 24 decisions. Open Colorado to show a retry plus a comparison correction. Eleven distinct cases involved assistance. The supplemental test was added after observing first-pass results. The original scores stay visible.

## Technical questions

**What did training change?** On 204 reused synthetic claims it recovered every field on 200, versus 94 with three examples. In 34 cases both outputs parsed but only the specialist reached the correct decision. Show the paired filter in the walkthrough.

**What did the rules add?** In a retrospective replay the count-field checks increased the first BLS study from 38 to 50 exact proofs. They also made 12 proposals requiring human inspection. They leave Indiana unresolved. Separately, one retry with the training instruction recovered the four rejected controls and three denominator examples. The raw metrics stay in the first column.

**What would you measure next?** With an editor, measure false approvals, missed valid claims, minutes to check each claim and time spent resolving review flags. There has been no newsroom pilot. The measured benefit is error detection on controlled exercises.

**What is the direct competitor comparison?** On 48 table statements our system returned 48 correct decisions, the three-example local control 45, and the plain base 17. The public numeric checker got 38 in its own native format. The different base, precision, and lack of calculator make it a contextual comparison. An earlier prompted control also reached 48 on a GPU. The two-world proof is the distinguishing capability.

## Short project description

A drop in the union membership rate from 10.3% to 10.1% hid an increase of 273,000 members. Two Worlds helps editors spot when a headline goes beyond the evidence. I trained Qwen3.5-4B with Adaption AutoScientist on 1,069 verified examples. The model extracts the figures and the comparison. An arithmetic checker constructs two populations that satisfy the same figures and reverse the headline. Across 50 US states and D.C., the specialist and checker produced 38 independently verified proofs, versus 14 with three demonstrations and zero for the base. In a balanced follow-up using the next two years of rates, it answered 42 of 51 correctly versus 24 and 14. The offline report lets you inspect every response, the source figures and the failures, then reproduce the results with one command.
