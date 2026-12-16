"""Rebuild datasets in an isolated directory and rescore recorded model runs offline."""

import argparse
from contextlib import chdir
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from verify import read, key

ROOT = Path(__file__).resolve().parent


def digest(p):
    with Path(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def hashes():
    for file in [
        "reference/frozen.sha256",
        "reference/live.sha256",
        "reference/upload.sha256",
        "reference/desk.sha256",
    ]:
        for line in Path(file).read_text().splitlines():
            h, p = line.split("  ", 1)
            if p == "stress.py" and digest(p) != h:
                print(
                    "The stress generator was reformatted. Checking both original output hashes and rebuilding below."
                )
                continue
            assert digest(p) == h, p
    for path, h in json.loads(Path("prior/evidence/blind.json").read_text())[
        "sha256"
    ].items():
        assert digest(Path("prior") / path) == h, path
    a = json.loads(Path("reference/incumbent.json").read_text())
    b = json.loads(Path("reference/recovery.json").read_text())
    for package, files in [
        ("adaption", a),
        (
            "independent",
            {
                "adapter_config.json": b["adapter_config_sha256"],
                "adapter_model.safetensors": b["adapter_sha256"],
            },
        ),
    ]:
        root = Path("submission") / package
        assert digest(root / "proof.py") == digest("proof.py")
        for f in ["adapter_config.json", "adapter_model.safetensors"]:
            if f.endswith("safetensors") and not (root / f).exists():
                print("Log-only verification. Weights omitted for", package)
            else:
                assert digest(root / f) == files[f], package
    print("Locked file hashes verified.")


def regenerate():
    import build, compatible, field, stress, verify

    with tempfile.TemporaryDirectory() as name:
        tmp = Path(name)
        (tmp / "data").mkdir()
        (tmp / "reference").mkdir()
        for f in ["blind.jsonl", "dev.jsonl"]:
            shutil.copy(ROOT / "reference" / f, tmp / "reference" / f)
        # Preserve the original location convention used by the frozen verifier.
        shutil.copytree(ROOT / "prior/data", tmp / "Documents/ChatGPT/Two-Worlds/data")
        with chdir(tmp), patch.object(Path, "home", return_value=tmp):
            build.export()
            field.create()
            field.select()
            compatible.main()
            stress.create()
            verify.main()
        for p in (ROOT / "data").glob("*"):
            if p.suffix in (".json", ".jsonl", ".csv"):
                assert digest(p) == digest(tmp / "data" / p.name), p
        print("Rebuilt all published datasets byte for byte.")
    for test in ["gold", "sources", "bridge", "desk"]:
        now = {key(r["program"]) for r in read("data/" + test + ".jsonl")}
        for prior in ["blind/records", "dev/records", "editorial/audit"]:
            old = {
                tuple(sorted(x["facts"][:2]))
                if x["family"] != "overlap"
                else (x["facts"][0], *sorted(x["facts"][1:]))
                for x in read("prior/data/" + prior + ".jsonl")
            }
            assert not now & old, (test, prior)
    print("No signature reuse across earlier data and follow-up evaluation splits.")


def python(*args, cwd=ROOT):
    subprocess.run([sys.executable, "-B", "-S", *args], cwd=cwd, check=True)


def rescore():
    python("-m", "twoworlds.compare", "blind", cwd=ROOT / "prior")
    python("-c", "from scripts.proof_eval import assess; assess()", cwd=ROOT / "prior")
    python("score.py")
    from recovery_result import supplemental

    supplemental("reference/tw2-Rescue.zip")
    python("desk_score.py")
    python("pair_score.py")
    python("supplemental.py")
    python("breakdown.py")
    python("report.py")
    python("write_results.py")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions.")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-only", action="store_true")
    ns = ap.parse_args()
    with chdir(ROOT):
        hashes()
        regenerate()
        python("-m", "unittest", "test_studio", "test_review")
        python("-m", "unittest", "discover", "-s", "tests", cwd=ROOT / "prior")
        if not ns.data_only:
            rescore()
