"""Verify and score the follow-up comparison without changing the frozen scores."""

from pathlib import Path
import hashlib, json, zipfile
from score import grade, metrics, cohorts, evaluate
from editor import check
from live_check import QUESTIONS


def load(file):
    return json.loads(Path(file).read_text())


def live():
    d = load("reference/tw2-Live.json")
    assert (
        d["adaption"]["adapter_sha256"]
        == load("reference/incumbent.json")["adapter_model.safetensors"]
    )
    assert (
        d["independent"]["adapter_model.safetensors"]
        == load("reference/recovery.json")["adapter_sha256"]
    )
    for (ev, q), r in zip(QUESTIONS, d["outputs"], strict=True):
        assert r == check(ev, q, r["raw_adaption"], r["raw_colab"])
        print(
            q, r["result"].get("status"), r["result"].get("decision", {}).get("verdict")
        )
    return d["outputs"]


def comparison():
    for line in Path("reference/extra.sha256").read_text().splitlines():
        h, p = line.split("  ")
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest() == h
    bridge = cohorts()["bridge"]
    prompts = [dict(id=r["id"], audit=r["input"]["audit"]) for r in bridge]
    examples = load("data/examples.json")["audit"]
    adapter = {
        "rescue": load("reference/recovery.json")["adapter_sha256"],
        "incumbent": load("reference/incumbent.json")["adapter_model.safetensors"],
    }
    out = {}
    with zipfile.ZipFile("reference/tw2-Extra.zip") as z:
        assert len(z.namelist()) == 8
        for k in ["plain", "three", "incumbent", "rescue"]:
            stem = k + "-audit"
            cfg = json.loads(z.read(stem + ".config.json"))
            h = cfg.pop("run_hash")
            assert cfg["condition"] == k and cfg["mode"] == "audit"
            assert not cfg["thinking"] and not cfg["sampling"] and cfg["limit"] == 320
            assert cfg["revision"] == "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
            assert cfg["demos"] == (examples if k == "three" else [])
            assert cfg.get("adapter_sha256") == adapter.get(k)
            assert (
                hashlib.sha256(
                    json.dumps([cfg, prompts], sort_keys=True).encode()
                ).hexdigest()
                == h
            )
            raw = [json.loads(line) for line in z.read(stem + ".jsonl").splitlines()]
            assert all(
                a["id"] == b["id"] and a["run_hash"] == h
                for a, b in zip(raw, prompts, strict=True)
            )
            marks = [
                grade(r, v["output"], "audit") for r, v in zip(bridge, raw, strict=True)
            ]
            out[k] = dict(metrics=metrics(marks), marks=marks, rows=raw, config=cfg)
            print(
                stem,
                out[k]["metrics"]["correct"],
                out[k]["metrics"]["perfect"],
                out[k]["metrics"]["invalid"],
            )
    for k in ("incumbent", "rescue"):
        assert [r["prompt_sha256"] for r in out[k]["rows"]] == [
            r["prompt_sha256"] for r in out["plain"]["rows"]
        ]
    Path("results/extra.json").write_text(json.dumps(out, indent=2))


def append(data):
    for k, d in load("results/extra.json").items():
        data["m"]["bridge-" + k + "-audit"] = d["metrics"]
        data["a"].setdefault(k + "-audit", {}).update(
            {
                r["id"]: dict(raw=r["output"], pred=evaluate(r["output"], "audit")[0])
                for r in d["rows"]
            }
        )
    data["live"] = load("reference/tw2-Live.json")["outputs"]


if __name__ == "__main__":
    live()
    comparison()
