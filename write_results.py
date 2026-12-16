"""Build a readable report directly from the scored prediction logs."""

from pathlib import Path
import json
from first import append


def load(file):
    return json.loads(Path(file).read_text())


def write():
    data = {"m": load("results/metrics.json"), "rows": {}, "a": {}}
    append(data)
    from supplemental import append as add_extra

    add_extra(data)
    m = data["m"]
    m.update(load("results/stress.json"))
    review = load("results/paired.json")["summary"]["gold"]
    changes = load("results/paired-diagnostics.json")

    def table(name, mode, keys):
        out = [
            "| System | Correct | Complete groups | False approvals | Missed approvals | Invalid | Proofs | Exact facts |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
        names = {
            "plain": "Base",
            "three": "Base + three examples",
            "rescue": "Colab adapter",
            "incumbent": "Adaption A",
            "rival": "Numeric Fact-Checker v3",
        }
        for key in keys:
            w = m[name + "-" + key + "-" + ("native" if key == "rival" else mode)]
            proofs = (
                str(w["proof"]) + "/" + str(w["unknown"])
                if mode != "short" and w["unknown"]
                else "—"
            )
            exact = str(w["exact"]) + "/" + str(w["n"]) if mode == "translate" else "—"
            out.append(
                f"| {names[key]} | {w['correct']}/{w['n']} | {w['perfect']}/{w['groups']} | {w['false_approval']}/{w['n'] - w['positive']} | {w['missed']}/{w['positive']} | {w['invalid']} | {proofs} | {exact} |"
            )
        return "\n".join(out)

    prior = ["plain", "three", "incumbent"]
    matched = ["plain", "three", "rescue"]
    all_models = prior + ["rescue"]
    rival = m["bridge-rival-native"]
    d = changes["incumbent-short-vs-three"]
    a = m["gold-incumbent-audit"]
    report = f"""# Two Worlds · What an editor can verify

**The Adaption model solved 30 of 100 blind groups. The strongest prompt baseline solved six.** Each group needs three correct answers, including a draft that should be accepted, one that should be rejected and one that needs more information. A second, separately trained Colab system then tackled the harder problem of proving why the information was insufficient.

[Open the claim browser](<Two Worlds.html>) · [Data notes](Data.md) · [Evaluation protocol](Protocol.md) · [Raw predictions](results/)

## 1. Adaption entry

On the original 300 blind label questions, Adaption A corrected 56 mistakes made by the three-example baseline and introduced 16 new errors. It gained 26 complete groups and lost two. The net change was **24 percentage points**, with a paired 95% bootstrap interval of 15 to 33 points, resampling 100 underlying sources 10,000 times. The same comparison against the plain base gained 30 points, with an interval of 21 to 39.

{table("blind", "short", prior)}

On the 60 separately written synthetic questions within this study, A got 40 right against 30 and 37. Adaption’s own on-dataset preference chart favored the base 54% to 46%. Human-style preference and exact correctness measure different outcomes. The training log’s data-quality increase of 5.0 to 9.3 concerns rewritten data. We kept original fields after inspecting changes in the target decisions.

### Could the model defend its verdict?

The [sample](prior/evidence/audit-selection.json) selected 30 whole groups by hash, before local scoring. These 90 items overlap the 300 above. A valid proof needs a nonblank request and two feasible examples, the first making the draft true and the second false. Every known total, percentage and survey margin must be preserved. The validator does not grade the quality of the prose.

{table("sample", "audit", prior)}

On 12 failed proofs, six violated the rates, five gave the same outcome twice and one reversed the order. This led directly to a design change. Give the model the language task of extracting the claim, then independently construct and check the arithmetic.

## 2. Fresh experiment

The second [protocol](Protocol.md) locked 60 groups of three plus 12 zero-rate pairs. The 204 prompts contain 144 count claims, 36 set intersections, 12 point changes and 12 relative changes. No numerical signature matched either training set. The two training sets themselves share 59 signatures. These are synthetic English questions drawn from a limited set of constructions.

**Training provenance.** The second Adaption workflow produced no downloadable model after six attempts, covering two instruction variants and 4B and 2B configurations. The table row called Colab adapter is the independent fallback trained on the original 2,520 examples, with a smaller LoRA rank. It is not an AutoScientist result. The protocol's intended second platform model is absent. Its planned comparison is presented as a follow-up using the Colab weights.

### Direct label, no checker

{table("gold", "short", all_models)}

On a new set in the original label format, A corrected {len(d["fixed"])} of the three-example model’s errors and introduced {len(d["lost"])} new ones. All three original conditions ran on T4. The separate Colab adapter ran on L4.

### Direct JSON audit, no checker

{table("gold", "audit", all_models)}

A supplied {a["proof"]} valid opposing proofs, out of 60 needed. In this mode every model writes its own reasoning and witnesses. Malformed replies fail under the frozen parser. The measurements include instruction-following and formatting.

### Model translation with the same exact checker

{table("gold", "translate", all_models)}

The checker sees the translation alone. It cannot fetch a gold answer, the original text or a group ID. All 204 Colab translations matched the typed references, including operators, signs and null totals. All 60 ambiguous cases had valid opposing examples. A was trained to answer directly and returned incompatible responses on every prompt in this new format. Its zero is a format failure. The plain and prompted baselines also produced many malformed responses. The measured gains include the ability to express the task in the requested schema.

The Colab system gained 83.33 percentage points on complete triples over the three-example baseline with the same checker. A paired 95% interval over groups is 73.33 to 91.67 points. The sample shares templates and generation rules with the training task. No estimate here warrants automatic publication.

### Hardware-matched translation replay

{table("replay", "translate", matched)}

The replay runs the same prompts with the companion adapter enabled or disabled on one L4. The base changed by one answer across runs. This replay adds no independent evidence groups.

## 3. Transfer and robustness

**Reported percentages.** Each of 12 rate pairs from the ONS and Pew supports three constructed questions with totals hidden. For these questions the unit being asked about predicts the label, so a high verdict score alone could be misleading. Exact field matches test more than label choice. This is a reasoning exercise on displayed values.

{table("sources", "translate", matched)}

**Separately written editorial stress test.** Twelve additional groups cover unfamiliar prose about counts and set intersections. Written after the first Colab scores were available, these are exploratory checks.

{table("desk", "translate", matched)}

## 4. Direct public comparison

We ran [Numeric Fact-Checker v3](https://huggingface.co/Padmini1/adaption_numeric_fact_checker_v3_augm) on its own Qwen3-4B-Base with its native table, question and claimed answer. It received no examples, no system prompt, greedy decoding and up to 400 output tokens. We required one explicit verdict line. Two Worlds received the same numeric statements as direct label questions, including the option to say insufficient. All 48 are answerable. Twelve pairs reuse the source rates, twelve use constructed business rates. The base models, output formats and generation budgets differ. These are project-created comparisons, not an official evaluation.

{table("bridge", "short", all_models + ["rival"])}

The public model gave {rival["correct"]}/48 correct verdicts with {rival["invalid"]} unparseable responses. Its [optional calculator](https://github.com/Padmini-Matam/numeric-fact-checker) was outside this direct comparison. The raw comparison favors Numeric Fact-Checker v3 over either Two Worlds adapter in label-only mode.

### Exploratory direct audits

After observing the direct label results, we ran a [supplemental test](Supplement.md) giving all four Qwen3.5 conditions their existing 320-token audit format to allow an explanation before choosing a verdict. No arithmetic tool was available. These are the same 48 cases. The last row repeats the original public result as a reference.

{table("bridge", "audit", all_models + ["rival"])}

### Translations with a checker

The Colab system and three-example base tie at 48/48 with the same Two Worlds checker. This subset therefore supplies no evidence of an advantage from training in this mode. The comparator's calculator-assisted system was not evaluated.

{table("bridge", "translate", matched)}

[Every answerable claim side by side](results/side-by-side.csv) · [Group and row changes](results/paired-diagnostics.json) · [Results by claim type](results/by-family.csv)

## 5. How the two models work together

This is an exploratory product workflow designed after scoring. It does not change either model’s score. Adaption proposes a verdict and examples. The companion model independently extracts the facts. The exact checker rejects infeasible scenarios, replaces failed proofs and flags disagreement for review. On the 204 cases, {review["agreed"]} cases passed the agreement check and {review["review"]} were flagged for review due to disagreement or a malformed or infeasible audit. Of 60 ambiguous claims, {review["adaption_proof"]} used verified Adaption scenarios and {60 - review["adaption_proof"]} used witnesses from the checker. All {review["valid"]} final proofs passed the arithmetic validator. Review flags are visible in [the recorded replay](results/paired.json). Agreement cannot catch a shared misunderstanding.

### A disagreement worth seeing

In a separate six-example T4 reload test, both adapters read the same census excerpt. The Adaption model correctly calculated a change from 64.3% to 62.5% as a 1.8-point decline and about a 2.8% relative decline. It nevertheless approved the proposed 1.8% relative decline. The companion extracted a relative comparison against −1.8. Exact arithmetic contradicted that claim and the review screen flagged the disagreement. The displayed rates are treated as exact for this exercise. These six examples demonstrate behavior and are excluded from the benchmark totals. [See all six saved runs](reference/tw2-Live.json).

**Read the columns.** False approvals count unsupported drafts approved. Missed approvals count supported drafts without an approval. Invalid responses are included among errors. Complete groups require every verdict correct. Pairs are used only for the 48-question comparison. The 24 zero-rate cases affect row-level results only. Exact facts require equality of every typed field. No secondary interval is adjusted for multiple comparisons.
"""
    Path("Evaluation.md").write_text(report)


if __name__ == "__main__":
    write()
