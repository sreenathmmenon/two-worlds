"""Validate the GPU outputs offline and refuse mismatched or incomplete result bundles."""

import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from twoworlds.compare import check_log, evaluate
from twoworlds.seal import read


def collect(archive, split):
    target = Path("results", split)
    files = ["adapted"] if split == "dev" else ["plain", "three", "adapted"]
    expected = {
        name + "-short." + suffix
        for name in files
        for suffix in ["jsonl", "config.json"]
    }
    source = Path("data", split)
    check = json.loads(Path("evidence/adapter.json").read_text())
    with TemporaryDirectory() as temp, zipfile.ZipFile(archive) as z:
        out = Path(temp)
        if len(z.namelist()) != len(expected) or set(z.namelist()) != expected:
            raise ValueError("Check ZIP manifest")
        for info in z.infolist():
            if info.file_size > 3000000:
                raise ValueError("Unexpected file size")
            data = z.read(info)
            (out / info.filename).write_bytes(data)
            if (target / info.filename).exists() and (
                target / info.filename
            ).read_bytes() != data:
                raise ValueError("Conflicting logs")
        for name in files:
            cfg, keys, _, _, _ = check_log(
                out, name, read(source / "inputs.jsonl"), read(source / "records.jsonl")
            )
            if name == "adapted":
                if (
                    cfg["adapter_sha256"] != check["adapter_model.safetensors"]
                    or cfg["adapter_config_sha256"] != check["adapter_config.json"]
                ):
                    raise ValueError("Mismatch with exported adapter")
                if split == "dev" and keys != [
                    r["prompt_sha256"] for r in read(target / "plain-short.jsonl")
                ]:
                    raise ValueError("Prompt mismatch")
        target.mkdir(exist_ok=True)
        for name in expected:
            (target / name).write_bytes((out / name).read_bytes())
    print("Verified bundle digest", hashlib.sha256(archive.read_bytes()).hexdigest())
    evaluate(split)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("split", choices=["dev", "blind"])
    args = p.parse_args()
    collect(args.archive, args.split)
