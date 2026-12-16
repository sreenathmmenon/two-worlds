"""Collect only authenticated-by-manifest inputs and expected result log filenames."""

import argparse
from pathlib import Path
import json, hashlib, zipfile
from score import cohorts


def collect(file, label):
    modes = ["translate", "short", "audit"] if label != "rival" else ["native"]
    for mode in modes:
        stem = label + "-" + mode
        p = Path("results", stem + ".jsonl")
        c = p.with_suffix(".config.json")
        with zipfile.ZipFile(file) as archive:
            if p.name not in archive.namelist():
                continue
            for f in [p, c]:
                if archive.getinfo(f.name).file_size > 10**7:
                    raise ValueError("unexpected log size")
            payload = archive.read(p.name)
            config = archive.read(c.name)
        logs = [json.loads(l) for l in payload.splitlines()]
        expected = [
            dict(id=r["id"], **{mode: r["input"][mode]})
            for name, rs in cohorts().items()
            if (mode != "native" or name == "bridge")
            and (mode != "audit" or name != "bridge")
            for r in rs
        ]
        if len(logs) != len(expected):
            print(stem, "partial", len(logs))
            continue
        meta = json.loads(config)
        assert meta["condition"] == label and meta["mode"] == mode
        h = meta.pop("run_hash")
        assert all(
            l["id"] == e["id"] and l["run_hash"] == h
            for l, e in zip(logs, expected, strict=True)
        )
        assert (
            hashlib.sha256(
                json.dumps([meta, expected], sort_keys=True).encode()
            ).hexdigest()
            == h
        )
        if label != "rival":
            assert meta["revision"] == "851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a"
            assert meta["demos"] == (
                json.loads(Path("data/examples.json").read_text())[mode]
                if label == "three"
                else []
            )
            if label == "challenger":
                assert (
                    meta["adapter_sha256"]
                    == json.loads(Path("reference/checkpoint.json").read_text())[
                        "adapter_model.safetensors"
                    ]
                )
            if label == "incumbent":
                assert (
                    meta["adapter_sha256"]
                    == json.loads(Path("reference/incumbent.json").read_text())[
                        "adapter_model.safetensors"
                    ]
                )
        for target, b in [(p, payload), (c, config)]:
            if target.exists() and target.read_bytes() != b:
                raise ValueError("Existing run differs. Stop to review.")
            target.write_bytes(b)
        print(stem, len(logs), "verified", meta.get("gpu", ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    for label in ["plain", "three", "incumbent", "challenger", "rival"]:
        collect(args.file, label)
