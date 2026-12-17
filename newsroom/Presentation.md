# Two Worlds · 90 seconds at the judges’ table

**Open [the investigation](<../Start here.html>) in a browser.** The opening illustration needs no login or model download. The figures describe published estimates. Each comparison credits the first response unless the label explicitly says review or retry.

| Time | Screen | Narration |
|---|---|---|
| 0–12s | National membership rate | “The union membership rate fell from 10.3% to 10.1%. Would you print ‘Fewer workers belonged to a union’? Take a vote.” |
| 12–24s | Switch 10,000 to 11,000 | “The same rates allow 1,030 members to turn into 1,010 or 1,111. Only the size of the workforce changed.” |
| 24–32s | Reveal the published counts | “In the actual BLS release, the estimate rose by 273,000. That’s what a missing denominator can hide.” |
| 32–46s | Thirteen approvals | “Each system approved 13 headlines on later BLS exercises. The prompt backed five correctly. Two Worlds backed all 13 correctly. There were nine invalid responses. They count as misses.” |
| 46–61s | [Census](../review.html) | “I fine-tuned a 4B model on 1,069 verified examples. It extracted every field on 105 Census drafts. The three-example prompt managed 21. You can inspect every one of our 44 invalid answers here.” |
| 61–74s | Open a repeated-field response | “We recovered all 44 without calling the model again. You can read the rejected response, the correction, and the arithmetic side by side. I wanted a tougher test.” |
| 74–90s | [Electricity](../review.html#energy) | “I locked fresh claims across 48 geographies. With the same review, our system matched every field on 48, versus 39 and 36. See this rounding warning? Even a perfect calculation can need more precise inputs.” |

## The model and the arithmetic

I used Visualize to identify 55 changed verdicts in 1,676 comparable rewrites. I checked the training examples with Adaptive Data and a second implementation, then trained the 4B adapter with AutoScientist. All three systems use the same checker. Show the [first-pass records](acs/decisions.csv) and [review workload](acs/Results.md). The local calculator and the rounding example are independent mathematical demonstrations.

## The follow-up demonstration

Open the **later publication** section for the separate BLS follow-up. Point out the nine unusable first readings. With one retry for any rejected answer and identical field checks for every model, the specialist system recovered 51 of 51 decisions with exact inputs. The prompted and plain baselines got 28 and 24 decisions. Open Colorado to show a retry plus a comparison correction. Eleven distinct cases involved assistance. The supplemental test was added after observing first-pass results. The original scores stay visible.

## Technical questions

**What did training change?** On 204 reused synthetic claims it recovered every field on 200, versus 94 with three examples. In 34 cases both outputs parsed but only the specialist reached the correct decision. Show the paired filter in the walkthrough.

**What did the rules add?** In a retrospective replay the count-field checks increased the first BLS study from 38 to 50 exact proofs. They also made 12 proposals requiring human inspection. The latest year check resolves Indiana and Hawaii. See the [paired comparison](../Review.md). Separately, one retry with the training instruction recovered the four rejected controls and three denominator examples. The raw metrics stay in the first column.

**What would you measure next?** With an editor, measure false approvals, missed valid claims, minutes to check each claim and time spent resolving review flags. There has been no newsroom pilot. The measured benefit is error detection on controlled exercises.

**What is the direct competitor comparison?** On 48 table statements our system returned 48 correct decisions, the three-example local control 45, and the plain base 17. The public numeric checker got 38 in its own native format. The different base, precision, and lack of calculator make it a contextual comparison. An earlier prompted control also reached 48 on a GPU. The two-world proof is the distinguishing capability.

## Short project description

The US union membership rate fell. Membership rose by 273,000. Would your AI have caught the headline before it went to print?

Two Worlds gives editors a proof they can challenge. At 10.3%, 10,000 workers means 1,030 members. At 10.1%, 10,000 workers means 1,010 members, but 11,000 means 1,111. Same rates. Opposite headlines. The editor learns exactly which evidence to request.

Adaption Visualize exposed 55 rewrites that changed the verdict. I checked 1,069 training examples with Adaptive Data and an independent verifier, then fine-tuned Qwen3.5-4B with AutoScientist. The adapter extracts numbers, units and comparisons. A shared arithmetic checker tests the claim and constructs counterexamples.

On 153 Census exercises frozen before inference, Two Worlds extracted every field on 105 first attempts vs 21 with three examples and 3 for the plain base. It made zero false approvals vs 21 with examples. I kept all 44 invalid responses visible. The new reviewer recovered all 44 without a retry.

Then I locked a test using renewable electricity figures from 48 geographies. With identical review, Two Worlds got every field right on 48/48 vs 39 and 36. It got 60/60 on a separate synthetic challenge. None of the 108 rate pairs appeared in training.

Try the live investigation. Change one denominator, reveal the published counts, then inspect the model output, every intervention and the proof. One offline command checks all ten studies.
