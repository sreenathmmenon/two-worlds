import hashlib, json, subprocess, sys
from pathlib import Path

folder = Path(__file__).resolve().parent / "models"
tag = sys.argv[1] if len(sys.argv) > 1 else "base"
folder.mkdir(exist_ok=True)
repo = {
    "base": "mlx-community/Qwen3.5-4B-4bit",
    "large": "mlx-community/Qwen3.5-9B-4bit",
}[tag]
info = (
    folder.parent / "base-lock.json" if tag == "base" else folder / (tag + "-info.json")
)
if not info.exists():
    subprocess.run(
        [
            "curl",
            "-fsSL",
            "https://huggingface.co/api/models/" + repo + "?blobs=true",
            "-o",
            str(info),
        ],
        check=True,
    )
d = json.loads(info.read_text())
assert d["id"] == repo
dest = folder / tag
dest.mkdir(exist_ok=True)
for row in sorted(d["siblings"], key=lambda r: r["size"]):
    name = row["rfilename"]
    if name not in [
        "chat_template.jinja",
        "config.json",
        "model.safetensors.index.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "vocab.json",
        "merges.txt",
    ] and not name.endswith(".safetensors"):
        continue
    assert Path(name).name == name
    p = dest / name
    if not p.exists() or p.stat().st_size != row["size"]:
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--speed-limit",
                "1000",
                "--speed-time",
                "70",
                "-C",
                "-",
                "-o",
                str(p),
                "https://huggingface.co/" + repo + "/resolve/" + d["sha"] + "/" + name,
            ],
            check=True,
        )
    assert p.stat().st_size == row["size"]
    if "lfs" in row:
        with p.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == row["lfs"]["sha256"]
    else:
        assert (
            hashlib.sha1(
                ("blob " + str(row["size"]) + "\0").encode() + p.read_bytes()
            ).hexdigest()
            == row["blobId"]
        )
    print(name, row["size"], flush=True)
