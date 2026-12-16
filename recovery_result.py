"""Score the supplemental independent adapter with the exact frozen grader."""

from score import cohorts, grade, metrics, load, interval
from collect import collect
import json, hashlib, zipfile
from pathlib import Path
import sys


def weights(file):
    with zipfile.ZipFile(file) as z:
        recipe = json.loads(z.read("recipe.json"))
        config = json.loads(z.read("adapter_config.json"))
        assert recipe["epoch"] == 3 and len(recipe["logs"]) == 237
        assert (
            recipe["hash"]
            == hashlib.sha256(Path("data/TwoWorlds-Proof.csv").read_bytes()).hexdigest()
        )
        assert config["r"] == 16 and config["lora_alpha"] == 32
        with z.open("adapter_model.safetensors") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        with z.open("adapter_config.json") as f:
            cfg = hashlib.file_digest(f, "sha256").hexdigest()
        print(recipe["epoch"], len(recipe["logs"]), recipe["logs"][-1], digest)
        Path("reference/recovery.json").write_text(
            json.dumps(
                dict(
                    adapter_sha256=digest,
                    adapter_config_sha256=cfg,
                    recipe=recipe,
                    config=config,
                ),
                indent=2,
            )
        )


def supplemental(file):
    collect(file, "rescue")
    ref = json.loads(Path("reference/recovery.json").read_text())
    sets = cohorts()
    metrics_all = json.loads(Path("results/metrics.json").read_text())
    marks_all = json.loads(Path("results/marks.json").read_text())
    for mode in ["translate", "audit", "short"]:
        path = Path("results/rescue-" + mode + ".config.json")
        if not path.exists():
            continue
        cfg = json.loads(path.read_text())
        assert all(
            cfg[k] == ref[k] for k in ("adapter_sha256", "adapter_config_sha256")
        )
        ss = {k: v for k, v in sets.items() if mode != "audit" or k != "bridge"}
        outputs = load("rescue", mode, [r for g in ss.values() for r in g])
        for name, rows in ss.items():
            key = f"{name}-rescue-{mode}"
            m = [grade(r, outputs[r["id"]], mode) for r in rows]
            marks_all[key] = m
            v = metrics(m)
            print(
                key,
                {
                    k: v[k]
                    for k in [
                        "n",
                        "correct",
                        "perfect",
                        "proof",
                        "false_approval",
                        "invalid",
                        "exact",
                    ]
                },
            )
            if name == "gold" and mode == "translate":
                v["deltas"] = {
                    name: {
                        k: interval(m, marks_all[f"gold-{name}-translate"], k)
                        for k in ["correct", "perfect", "proof", "exact"]
                    }
                    for name in ["plain", "three", "incumbent"]
                    if f"gold-{name}-translate" in marks_all
                }
            metrics_all[key] = v
    Path("results/metrics.json").write_text(json.dumps(metrics_all, indent=2))
    Path("results/marks.json").write_text(json.dumps(marks_all))


if __name__ == "__main__":
    folder = Path("submission/independent")
    if (folder / "adapter_model.safetensors").exists():
        ref = json.loads(Path("reference/recovery.json").read_text())
        assert json.loads((folder / "recipe.json").read_text()) == ref["recipe"]
        assert (
            ref["recipe"]["hash"]
            == hashlib.sha256(Path("data/TwoWorlds-Proof.csv").read_bytes()).hexdigest()
        )
        assert len(ref["recipe"]["logs"]) == 237 and ref["recipe"]["epoch"] == 3
        for filename, key in [
            ("adapter_model.safetensors", "adapter_sha256"),
            ("adapter_config.json", "adapter_config_sha256"),
        ]:
            with (folder / filename).open("rb") as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == ref[key]
    else:
        weights(Path("../tw2-weights.zip"))
    if len(sys.argv) > 1:
        supplemental(sys.argv[1])
