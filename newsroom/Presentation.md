# Two Worlds · 90 seconds at the judges’ table

**Open [the investigation](<../Start here.html>) in a browser.** The opening illustration needs no login or model download. The figures describe published estimates. Each comparison credits the first response unless the label explicitly says review or retry.

| Time | Screen | Narration |
|---|---|---|
| 0–12s | National membership rate | “The union membership rate fell from 10.3% to 10.1%. Would you print ‘Fewer workers belonged to a union’? Take a vote.” |
| 12–24s | Switch 10,000 to 11,000 | “The same rates allow 1,030 members to turn into 1,010 or 1,111. Only the size of the workforce changed.” |
| 24–32s | Reveal the published counts | “In the actual BLS release, the estimate rose by 273,000. That’s what a missing denominator can hide.” |
| 32–46s | Thirteen approvals | “Each system approved 13 headlines on later BLS exercises. The prompt backed five correctly. Two Worlds backed all 13 correctly. There were nine invalid responses. They count as misses.” |
| 46–61s | Select Michigan | “This draft turned an increase in share into an increase in people. The prompt approved it. The trained model read the missing totals correctly. Our shared checker can exhibit both outcomes.” |
| 61–77s | Census · California | “I froze another publisher’s figures before running the models. On 153 new exercises, Two Worlds extracted every field 105 times, versus 21 with examples and 3 without. Forty-four responses failed validation. Open any one.” |
| 77–90s | Reveal possible unrounded rates | “The table shows 6.4% and 5.9%. Why does the Census Bureau report a drop of 0.4 points? It used the original estimates. We can show a pair that makes all three numbers true.” |

## The model and the arithmetic

I used Visualize to identify 55 changed verdicts in 1,676 comparable rewrites. I checked the training examples with Adaptive Data and a second implementation, then trained the 4B adapter with AutoScientist. All three systems use the same checker. Show the [first-pass records](acs/decisions.csv) and [review workload](acs/Results.md). The local calculator and the rounding example are independent mathematical demonstrations.

## The follow-up demonstration

Open the **later publication** section for the separate BLS follow-up. Point out the nine unusable first readings. With one retry for any rejected answer and identical field checks for every model, the specialist system recovered 51 of 51 decisions with exact inputs. The prompted and plain baselines got 28 and 24 decisions. Open Colorado to show a retry plus a comparison correction. Eleven distinct cases involved assistance. The supplemental test was added after observing first-pass results. The original scores stay visible.

## Technical questions

**What did training change?** On 204 reused synthetic claims it recovered every field on 200, versus 94 with three examples. In 34 cases both outputs parsed but only the specialist reached the correct decision. Show the paired filter in the walkthrough.

**What did the rules add?** In a retrospective replay the count-field checks increased the first BLS study from 38 to 50 exact proofs. They also made 12 proposals requiring human inspection. They leave Indiana unresolved. Separately, one retry with the training instruction recovered the four rejected controls and three denominator examples. The raw metrics stay in the first column.

**What would you measure next?** With an editor, measure false approvals, missed valid claims, minutes to check each claim and time spent resolving review flags. There has been no newsroom pilot. The measured benefit is error detection on controlled exercises.

**What is the direct competitor comparison?** On 48 table statements our system returned 48 correct decisions, the three-example local control 45, and the plain base 17. The public numeric checker got 38 in its own native format. The different base, precision, and lack of calculator make it a contextual comparison. An earlier prompted control also reached 48 on a GPU. The two-world proof is the distinguishing capability.

## Short project description

A drop in the union membership rate from 10.3% to 10.1% hid an increase of 273,000 members. Two Worlds helps editors spot when a headline goes beyond the evidence. I trained Qwen3.5-4B with Adaption AutoScientist on 1,069 verified examples. The model extracts the figures and the comparison. An arithmetic checker constructs two populations that satisfy the same figures and reverse the headline. Across 50 US states and D.C., the specialist and checker produced 38 independently verified proofs, versus 14 with three demonstrations and zero for the base. In a balanced follow-up using the next two years of rates, it answered 42 of 51 correctly versus 24 and 14. The offline report lets you inspect every response, the source figures and the failures, then reproduce the results with one command.
