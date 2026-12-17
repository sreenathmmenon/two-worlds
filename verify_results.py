"""Offline, read-only verification of the judge kit. No model, network or package installs."""

import subprocess, sys, hashlib, tempfile, shutil, json
from pathlib import Path

root = Path(__file__).resolve().parent


def check():
    if not __debug__ or sys.version_info < (3, 12):
        raise SystemExit("Use Python 3.12+ without -O.")

    def digest(file):
        return hashlib.sha256(file.read_bytes()).hexdigest()

    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp)
        manifest = root / "SHA256SUMS"
        source = root
        if not manifest.exists():
            from zipfile import ZipFile

            archive = root / "release/Two-Worlds-Judge-Kit.zip"
            if not archive.is_file():
                raise SystemExit("Extract the entire judge kit, including SHA256SUMS.")
            assert (
                digest(archive) == archive.with_suffix(".sha256").read_text().split()[0]
            )
            with ZipFile(archive) as z:
                source = dest / "kit"
                assert all(
                    not Path(n).is_absolute() and ".." not in Path(n).parts
                    for n in z.namelist()
                )
                z.extractall(source)
                lines = z.read("SHA256SUMS").decode().splitlines()
        else:
            lines = manifest.read_text().splitlines()
        for line in lines:
            expected, name = line.split("  ", 1)
            path = source / name
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            assert (
                path.is_file() and not path.is_symlink() and digest(path) == expected
            ), "Modified or missing file: " + name
            (dest / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, dest / name)
        print("Checked", len(lines), "manifest entries.")
        for name in [
            "test_newsroom",
            "guard_test",
            "test_release",
            "specialist_score",
            "switch_test",
            "transfer_score",
            "bls_score",
            "retry_score",
            "replay_review",
            "forward_score",
            "second_score",
            "production_replay",
            "acs_score",
            "acs_review_score",
            "acs_rounding",
            "decision_report",
            "test_external",
        ]:
            script = "newsroom/" + name + ".py"
            p = subprocess.run(
                [sys.executable, "-B", "-S", script],
                cwd=dest,
                capture_output=True,
                text=True,
            )
            if p.returncode:
                raise SystemExit(script + " failed\n" + p.stderr)
            print("OK", script)
        for line in lines:
            expected, name = line.split("  ", 1)
            assert digest(dest / name) == expected, "Replay differed: " + name
        s = json.loads((dest / "scorecard.json").read_bytes())
        for key in ["heldout", "switch36", "unseen_pairs_only"]:
            print(
                key,
                ", ".join(
                    k + " " + str(v["correct"]) + "/" + str(v["n"])
                    for k, v in s[key].items()
                ),
            )
        print(
            "Census first-pass verdicts out of 153",
            {
                name: s["acs"][name]["correct"]
                for name in ("plain", "three", "specialist")
            },
        )
        print("BLS proof checks", s["bls51"]["specialist"]["verified"], "/ 51")
        print(
            "All stored comparison scores reproduced. No new model inference was run."
        )


if __name__ == "__main__":
    check()
