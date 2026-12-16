from pathlib import Path
import json

here = Path(__file__).resolve().parent
folder = here / "field500"
names = {
    "plain": "Base 4B",
    "three": "4B with three examples",
    "incumbent": "Adaption A",
    "rescue": "Independent B",
    "large": "Base 9B",
}
s = json.loads((folder / "summary.json").read_text())
summary = s["summary"]
post = json.loads((folder / "posthoc.json").read_text())
out = [
    "# Field 500 · evidence for the editor",
    "",
    "[Inspect every decision](<Read the evidence.html>) · [Protocol](Protocol.md) · [Inputs](prompts.jsonl) · [Sources](sources.jsonl) · [Raw runs](tw2-Field500.zip) · [Full metrics](summary.json)",
    "",
]
for mode, target, heading in [
    ("short", "incumbent", "Direct labels"),
    ("translate", "rescue", "Interpretation with a shared arithmetic checker"),
]:
    out += [
        "## " + heading,
        "",
        "| Model | Correct / 500 | Complete / 100 | False approvals / 300 | Missed approvals / 200 | Ambiguities found / 100 | Invalid | Exact programs / 500 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for tag in ["plain", "three", "large", target]:
        r = summary[tag + "-" + mode]
        out.append(
            f"| {names[tag]} | {r['correct']} | {r['groups']} | {r['false_approval']} | {r['missed_approval']} | {r['ambiguous']} | {r['malformed']} | {r['exact'] if r['exact'] is not None else '—'} |"
        )
    r = summary[target + "-" + mode]
    out += [
        "",
        f"Excluding one 96% and 99% pair seen in older evaluation material, {names[target]} got {r['excluding_repeated']['correct']}/495 claims and {r['excluding_repeated']['groups']}/99 groups right. Neither training dataset included that pair.",
        "",
    ]
out += [
    "## What broke",
    "",
    "A larger decrease has a more negative signed value. In all 100 incorrect decisions from the companion, the translated program used the wrong comparison on a decline. One further case swapped the two rates and still produced the expected uncertainty label. The exact-field score catches that mistake.",
    "",
    "After inspecting those errors, I implemented a comparator check for explicitly stated magnitudes. Its inputs are the model program and the claim. The rule has no access to the source table or reference answer. The following replay is diagnostic and was designed after seeing the errors.",
    "",
    "| Model | Original correct | With comparison check | Fixed | Regressions | False approvals after check |",
    "|---|---:|---:|---:|---:|---:|",
]
for k in ("plain", "three", "large", "rescue"):
    t = post[k]["totals"]
    out.append(
        f"| {names[k]} | {t['old']} | {t['new']} | {t['fixed']} | {t['regressed']} | {t['after']} |"
    )
out += [
    "",
    "## Direction 120 · fresh wording and rates",
    "",
    "I locked the comparison rule and then tested it on 120 further pairs. Each supplies one signed-change question, with 60 increases and 60 decreases. The language includes “over”, “under”, “at least”, “at most” and “exactly”. This is a targeted arithmetic test with related templates. It uses local 4-bit inference, so it is separate from the L4 results above.",
    "",
    "The base went from 38 to 56 correct. The companion went from 98 to 114 with 16 fixes, zero regressions and six false approvals. It exactly recovered 108 programs after correction. A subsequent sign-conflict check withheld 12 of these 120 decisions on replay, including six otherwise correct ones and all six errors. This last abstention rule was designed after review. Do not treat it as a new blind result. [Read the per-case differences](../direction120/summary.json).",
    "",
    "## Scope",
    "",
    "The World Bank supplies the published indicator values. All headlines and the ten-domain sample were constructed for this project. We treat rates rounded to one decimal as exact for these exercises. The same 100 source pairs support both comparisons. These tests do not assess source truth, natural newsroom prevalence or official contest standings. [Method and attribution](../Review.md).",
]
(folder / "Results.md").write_text("\n".join(out) + "\n")
