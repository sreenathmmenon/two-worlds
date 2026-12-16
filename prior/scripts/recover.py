"""Recover the saved Colab output in the exact input order. Never run notebook source."""

import ast
import base64
import hashlib
import json
import re
import zlib
from pathlib import Path

from twoworlds.seal import read
from twoworlds.verify import require


def recover():
    notebook = Path("evidence/dev-executed.ipynb")
    cells = json.loads(notebook.read_text())["cells"]

    def code(i):
        return "".join(cells[i]["source"])

    def out(i):
        return "".join(
            "".join(o.get("text", []))
            for o in cells[i].get("outputs", [])
            if o.get("name") == "stdout"
        )

    material = re.search(r"b64decode\('([A-Za-z0-9+/=]+)'\)", code(1)).group(1)
    raw = zlib.decompress(base64.b64decode(material))
    require(
        raw == Path("data/dev/inputs.jsonl").read_bytes(), "Wrong inputs or ordering"
    )
    inputs = list(map(json.loads, raw.splitlines()))
    require(
        "run(tuned,tok,model_meta,inputs,[],'short','adapted')" in code(4),
        "Different condition",
    )
    require(
        Path("scripts/inference.py").read_text().split("if __name__ ==")[0].strip()
        in code(2),
        "Different decoding code",
    )
    meta = ast.literal_eval(out(2).splitlines()[0])
    verified = ast.literal_eval(out(3).splitlines()[1])
    artifact = json.loads(Path("evidence/adapter.json").read_text())
    require(
        all(artifact[k] == v for k, v in verified.items())
        and "Verified every loaded adapter tensor." in out(3),
        "Wrong adapter",
    )
    response = out(4).split("OUTPUT adapted ")[1].splitlines()[0]
    replies = json.loads(response)
    require(
        len(inputs) == len(replies) == 180 and "adapted 180 of 180" in out(4),
        "Partial predictions",
    )
    directory = Path("results/dev")
    plain = read(directory / "plain-short.jsonl")
    require(
        [p["id"] for p in plain] == [i["id"] for i in inputs], "Misordered baseline"
    )
    base_cfg = json.loads((directory / "plain-short.config.json").read_text())
    require(all(base_cfg[k] == v for k, v in meta.items()), "Runtime drift")
    cfg = dict(
        meta,
        condition="adapted",
        mode="short",
        limit=12,
        demos=[],
        batch=8,
        adapter_sha256=verified["adapter_model.safetensors"],
        adapter_config_sha256=verified["adapter_config.json"],
        provenance="Recovered from printed Colab outputs. IDs by input order. Prompt hashes inherited from matching plain control. Run hash identifies this recovery. PEFT version unavailable.",
        notebook_sha256=hashlib.sha256(notebook.read_bytes()).hexdigest(),
    )
    cfg["run_hash"] = hashlib.sha256(
        json.dumps([cfg, inputs], sort_keys=True).encode()
    ).hexdigest()
    log = [
        dict(
            id=row["id"],
            output=y,
            run_hash=cfg["run_hash"],
            prompt_sha256=row["prompt_sha256"],
            prompt_hash_source="plain-short.jsonl",
        )
        for row, y in zip(plain, replies, strict=True)
    ]
    directory = Path("evidence/recovered")
    directory.mkdir(exist_ok=True)
    (directory / "adapted-short.config.json").write_text(json.dumps(cfg, indent=2))
    (directory / "adapted-short.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in log)
    )
    print(
        "Recovered",
        len(log),
        "unedited outputs from saved notebook",
        cfg["notebook_sha256"],
    )


if __name__ == "__main__":
    recover()
