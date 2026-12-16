"""Extract the three audit logs and collect raw evidence, using the frozen scoring rules."""

import json
import zipfile
from pathlib import Path

from scripts.proof_eval import assess
from twoworlds.score import parse
from twoworlds.seal import read
from twoworlds.verify import U, proof_ok, require


def main():
    root = Path("results/blind")
    models = ["plain", "three", "adapted"]
    files = {
        m + "-audit." + suffix for m in models for suffix in ["jsonl", "config.json"]
    }
    archive = Path("evidence/blind-audit-original.zip")
    with zipfile.ZipFile(archive) as z:
        require(
            set(z.namelist()) == files and len(z.namelist()) == 6, "unexpected files"
        )
        for f in files:
            require(z.getinfo(f).file_size < 2_000_000, "unexpected size")
            data = z.read(f)
            require(
                not (root / f).exists() or (root / f).read_bytes() == data,
                "different previous log",
            )
            (root / f).write_bytes(data)
    assess()
    cases = json.loads(Path("evidence/audit-comparison.json").read_text())["cases"]
    labels = {"plain": "Base", "three": "Base + 3 examples", "adapted": "Two Worlds"}
    output = [
        "## Detailed answers on 30 matched groups",
        "",
        "We selected 18 count, 7 unit and 5 survey groups by hash before local scoring. The same 90 prompts were issued to all three systems. The stricter task asks for a five-field JSON response, with two possible scenarios whenever information is insufficient.",
        "",
        "| Model | Strict format | Correct verdict in format | All three correct | Valid opposite worlds |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    table = {}
    refs = {r["id"]: r for r in read("data/blind/records.jsonl")}
    for model in models:
        m = cases[model]
        output.append(
            f"| {labels[model]} | {90 - m['invalid_or_missing']['count']}/90 | {m['accuracy']['count']}/90 | {m['complete_groups']['count']}/30 | {m['opposite_worlds']['count']}/30 |"
        )
        for d in read(root / (model + "-audit.jsonl")):
            r = refs[d["id"]]
            v, obj = parse(d["output"], "audit")
            table.setdefault(r["id"], {})[model] = dict(
                reply=d["output"],
                verdict=v,
                proof=bool(obj and proof_ok(r, obj))
                if r["target"]["verdict"] == U
                else None,
            )
    output.extend(
        [
            "",
            "Opposite worlds are scored over all 30 unresolved items, including malformed and missing responses. The checker enforces the given totals, exact rates, nonnegative integers, survey marginals, a nonempty missing fact and true-first, false-second order. It does not certify the quality of free-text explanations or corrections.",
            "",
        ]
    )
    summary = Path("Evaluation.md")
    summary.write_text(
        summary.read_text().split("## Detailed answers")[0].rstrip()
        + "\n\n"
        + "\n".join(output)
    )
    Path("evidence/proof-details.json").write_text(json.dumps(table, indent=2))


if __name__ == "__main__":
    main()
