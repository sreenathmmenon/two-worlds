"""Local MLX inference. One model, two independently validated LoRA parameter sets."""

from pathlib import Path
import hashlib, json, sys
import mlx.core as mx
from mlx.utils import tree_unflatten
from mlx_lm import load, generate
from mlx_lm.tuner.lora import LoRALinear

here = Path(__file__).resolve().parent
root = here.parent
sys.path.insert(0, str(root))
from proof import SCHEMA, AUDIT
from fallback import select_reading


def checksum(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


class Reader:
    def __init__(self, mode="replicate", single=None, pinned=None):
        if not __debug__:
            raise RuntimeError("Enable Python assertions")
        base = here / "models/base"
        info = json.loads((here / "base-lock.json").read_bytes())
        assert info["sha"] == "0e7ffd5c629ef7719d4cbc04069232580bfa9d9c"
        for row in info["siblings"]:
            if row["rfilename"].endswith(".safetensors"):
                assert checksum(base / row["rfilename"]) == row["lfs"]["sha256"]
        self.model, self.tok = load(str(base))
        self.orig = dict(self.model.named_modules())
        self.layers = {}
        self.names = {}
        self.translator = "independent"
        if mode in ("desk", "single"):
            folder = single or here / "specialist77"
            ref = json.loads((folder / "checkpoint.json").read_bytes())
            assert ref["adapter_model.safetensors"] == (
                pinned
                or "d487227bce74abf34c9bec69ceff91d98fe1152754aa8811514bec636475e8ae"
            )
            self.attach(
                "specialist",
                folder,
                ref["adapter_model.safetensors"],
                ref["adapter_config.json"],
            )
            self.translator = "specialist"
            if mode == "single":
                return
        for tag, file in [("adaption", "incumbent"), ("independent", "recovery")]:
            if (
                tag == "independent"
                and mode == "desk"
                and not (
                    root / "submission/independent/adapter_model.safetensors"
                ).exists()
            ):
                continue
            ref = json.loads((root / "reference" / (file + ".json")).read_text())
            self.attach(
                tag,
                root / "submission" / tag,
                ref.get("adapter_model.safetensors", ref.get("adapter_sha256")),
                ref.get("adapter_config.json", ref.get("adapter_config_sha256")),
            )

    def attach(self, tag, folder, sha, csha):
        weights = folder / "adapter_model.safetensors"
        config = folder / "adapter_config.json"
        assert checksum(weights) == sha and checksum(config) == csha
        cfg = json.loads(config.read_text())
        r = cfg["r"]
        assert (
            not cfg.get("use_rslora")
            and not cfg.get("use_dora")
            and not cfg.get("rank_pattern")
        )
        state = mx.load(str(weights))
        result = {}
        for k in state:
            if not k.endswith(".lora_A.weight"):
                continue
            prefix = k.removesuffix(".lora_A.weight")
            name = "language_model.model.layers." + prefix.split(".layers.")[1]
            layer = LoRALinear.from_base(
                self.orig[name], r=r, scale=cfg["lora_alpha"] / r
            )
            a, b = state[k].T, state[prefix + ".lora_B.weight"].T
            assert (
                name not in result
                and a.shape == layer.lora_a.shape
                and b.shape == layer.lora_b.shape
            )
            layer.lora_a = a.astype(mx.float32)
            layer.lora_b = b.astype(mx.float32)
            layer.eval()
            result[name] = layer
        assert len(result) * 2 == len(state) == 256
        if self.layers:
            assert set(result) == set(self.layers["plain"])
        else:
            self.layers["plain"] = {k: self.orig[k] for k in result}
        self.layers[tag] = result
        self.names[tag] = sha
        print(tag, len(state), "verified tensors", flush=True)

    def decode(self, tag, prompt, limit):
        self.model.update_modules(tree_unflatten(list(self.layers[tag].items())))
        text = self.tok.apply_chat_template(
            [dict(role="user", content=prompt)],
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
        tokens = self.tok.encode(text, add_special_tokens=False)
        return generate(
            self.model, self.tok, prompt=tokens, max_tokens=limit, verbose=False
        ).strip()

    def audit(self, ev, claim):
        suffix = "\nEvidence: " + ev + "\nClaim: " + claim
        schema = "[earlier total, later total, earlier count, later count]."
        translated = self.decode(self.translator, SCHEMA + suffix, 160)
        raw = self.decode("adaption", AUDIT + schema + suffix, 320)
        backup = None
        if self.translator == "specialist" and "independent" in self.layers:

            def backup():
                return self.decode("independent", SCHEMA + suffix, 160)

        return dict(
            select_reading(raw, translated, self.translator, backup), hashes=self.names
        )


if __name__ == "__main__":
    m = Reader()
    print(
        m.audit(
            "The share of households owning their home fell from 64.3% in 2011 to 62.5% in 2021. Neither household total is supplied.",
            "Fewer households owned their home in 2021.",
        )
    )
