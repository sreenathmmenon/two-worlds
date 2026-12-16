import io
import json
import struct
import tarfile
import tempfile
import unittest
from pathlib import Path

from scripts.checkpoint import CONFIG, WEIGHTS, extract_adapter
from twoworlds.compare import check_log
from twoworlds.seal import read


class CheckpointTests(unittest.TestCase):
    def test_adapter_files(self):
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            f = d / "example.tgz"
            header = json.dumps(
                {
                    "model.lora_A.weight": {
                        "shape": [1, 1],
                        "dtype": "F32",
                        "data_offsets": [0, 4],
                    }
                }
            ).encode()
            data = struct.pack("<Q", len(header)) + header + bytes(4)
            for duplicate in [False, True]:
                with tarfile.open(f, "w:gz") as tar:
                    for name, blob in [
                        (CONFIG, b'{"peft_type":"LORA"}'),
                        (WEIGHTS, data),
                        (CONFIG if duplicate else "ignored.py", b""),
                    ]:
                        info = tarfile.TarInfo("subdir/" + name)
                        info.size = len(blob)
                        tar.addfile(info, io.BytesIO(blob))
                if duplicate:
                    with self.assertRaises(ValueError):
                        extract_adapter(f)
                else:
                    self.assertEqual(extract_adapter(f, d)["tensor_count"], 1)
                    self.assertEqual((d / WEIGHTS).read_bytes(), data)
                    self.assertFalse((d / "ignored.py").exists())

    def test_no_answers(self):
        nb = json.loads(Path("notebooks/Two Worlds - dev checkpoint.ipynb").read_text())
        ctx = {}
        exec("".join(nb["cells"][1]["source"]), ctx)
        self.assertEqual(ctx["inputs"], read("data/dev/inputs.jsonl"))
        self.assertEqual(
            ctx["demos"],
            json.loads(Path("results/dev/three-short.config.json").read_text())[
                "demos"
            ],
        )
        for cell in nb["cells"][1:]:
            compile("".join(cell["source"]), "test", "exec")

    def test_controls(self):
        inputs = read("data/dev/inputs.jsonl")
        refs = read("data/dev/records.jsonl")
        for name, count in [("plain", 88), ("three", 100)]:
            log = check_log(Path("results/dev"), name, inputs, refs)
            self.assertEqual(log[2]["accuracy"]["count"], count)
        with self.assertRaises(ValueError):
            check_log(Path("results/dev"), "plain", inputs[::-1], refs)
