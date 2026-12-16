"""Inspect only the two PEFT files, without unpacking any archive paths or Python."""

import hashlib
import json
import struct
import tarfile
from pathlib import Path

CONFIG = "adapter_config.json"
WEIGHTS = "adapter_model.safetensors"


def extract_adapter(archive, out=None):
    info = {}
    with tarfile.open(archive, "r|*") as t:
        for member in t:
            key = Path(member.name).name
            if key not in (CONFIG, WEIGHTS):
                continue
            if key in info or not member.isfile() or member.size > 2**31:
                raise ValueError("Ambiguous or unsafe adapter archive")
            src = t.extractfile(member)
            h = hashlib.sha256()
            if key == CONFIG:
                if member.size > 2**20:
                    raise ValueError("Config too large")
                data = src.read()
                cfg = json.loads(data)
                if (
                    cfg.get("peft_type") != "LORA"
                    or cfg.get("auto_mapping")
                    and cfg["auto_mapping"].get("parent_library", "").split(".")[0]
                    != "transformers"
                ):
                    raise ValueError("Inspect adapter configuration")
                if out is not None:
                    (out / key).write_bytes(data)
                h.update(data)
                info["settings"] = {
                    k: cfg.get(k)
                    for k in [
                        "base_model_name_or_path",
                        "peft_type",
                        "r",
                        "lora_alpha",
                        "target_modules",
                        "task_type",
                    ]
                }
            else:
                prefix = src.read(8)
                n = struct.unpack("<Q", prefix)[0]
                if not 2 < n <= 32 * 1024**2:
                    raise ValueError("Unexpected header")
                header = src.read(n)
                params = json.loads(header)
                keys = sorted(k for k in params if k != "__metadata__")
                if not keys or not all(".lora_" in k for k in keys):
                    raise ValueError("Inspect non-LoRA tensors before loading")
                info["tensor_count"] = len(keys)
                info["sample_keys"] = keys[:2]
                h.update(prefix + header)
                dst = (out / key).open("wb") if out is not None else None
                try:
                    if dst:
                        dst.write(prefix + header)
                    while chunk := src.read(2**20):
                        h.update(chunk)
                        if dst:
                            dst.write(chunk)
                finally:
                    if dst:
                        dst.close()
            info[key] = h.hexdigest()
    if WEIGHTS not in info or CONFIG not in info:
        raise ValueError("Adapter not present in archive")
    return info
