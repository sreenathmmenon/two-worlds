from pathlib import Path
import hashlib, json, zipfile
from score import grade, metrics
from verify import read


def main():
    inputs = json.loads(Path("data/desk-test.json").read_text())
    rows = read("data/desk.jsonl") + read("data/gold.jsonl")
    assert all(
        r["id"] == q["id"] and r["input"]["translate"] == q["translate"]
        for r, q in zip(rows, inputs, strict=True)
    )
    res = {}
    raw = {}
    with zipfile.ZipFile("reference/tw2-Desk.zip") as f:
        for model, prefix in [
            ("rescue", "deskadapter"),
            ("plain", "deskplain"),
            ("three", "deskthree"),
        ]:
            cfg = json.loads(f.read(prefix + "-translate.config.json"))
            saved = cfg.pop("run_hash")
            assert cfg["gpu"] == "NVIDIA L4" and cfg["batch"] == 20
            assert cfg["demos"] == (
                json.loads(Path("data/examples.json").read_text())["translate"]
                if model == "three"
                else []
            )
            if model == "rescue":
                assert (
                    cfg["adapter_sha256"]
                    == json.loads(Path("reference/recovery.json").read_text())[
                        "adapter_sha256"
                    ]
                )
            assert (
                hashlib.sha256(
                    json.dumps([cfg, inputs], sort_keys=True).encode()
                ).hexdigest()
                == saved
            )
            payload = f.read(prefix + "-translate.jsonl")
            logs = [json.loads(l) for l in payload.splitlines()]
            assert [o["id"] for o in logs] == [r["id"] for r in rows]
            assert all(l["run_hash"] == saved for l in logs)
            marks = [
                grade(r, l["output"], "translate")
                for r, l in zip(rows, logs, strict=True)
            ]
            for name, group in [("desk", marks[:36]), ("replay", marks[36:])]:
                m = metrics(group)
                res[name + "-" + model + "-translate"] = m
                print(
                    name,
                    model,
                    *(
                        m[k]
                        for k in (
                            "correct",
                            "perfect",
                            "proof",
                            "false_approval",
                            "invalid",
                            "exact",
                        )
                    ),
                )
            raw[model] = {l["id"]: l["output"] for l in logs}
            for ext in [".jsonl", ".config.json"]:
                filename = prefix + "-translate" + ext
                Path("reference", filename).write_bytes(f.read(filename))
    Path("results/stress.json").write_text(json.dumps(res, indent=2))
    Path("results/stress-raw.json").write_text(json.dumps(raw))


if __name__ == "__main__":
    main()
