"""Exercise locally generated packaging and notebook code with real model archives."""

import json, hashlib
import os
from pathlib import Path
import tempfile
import unittest
import zipfile
from contextlib import chdir

from submission.independent.infer import validate

ROOT = Path(__file__).resolve().parent


class Packaging(unittest.TestCase):
    def test_notebook_syntax(self):
        for path in ROOT.glob("TwoWorlds-*.ipynb"):
            n = json.loads(path.read_text())
            for j, cell in enumerate(n["cells"]):
                if cell["cell_type"] == "code":
                    compile("".join(cell["source"]), str(path) + str(j), "exec")

    @unittest.skipUnless(
        (ROOT / "release/Two-Worlds-Adaption.zip").exists(), "Requires both model ZIPs"
    )
    def test_zip_setup(self):
        n = json.loads((ROOT / "TwoWorlds-Playground.ipynb").read_text())
        # Exercise just the included stdlib loading section, without installing GPU libraries.
        setup = "".join(n["cells"][1]["source"])
        source = setup[setup.index("sources=") : setup.index("sys.path.insert")]
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
            for tag in ("Adaption", "Companion"):
                z = "Two-Worlds-" + tag + ".zip"
                os.symlink(ROOT / "release" / z, z)
            exec(source, dict(Path=Path, zipfile=zipfile, hashlib=hashlib))
            for f in Path("two_worlds_play").rglob("*"):
                if f.is_file():
                    with (
                        f.open("rb") as x,
                        (ROOT / f.relative_to("two_worlds_play")).open("rb") as y,
                    ):
                        self.assertEqual(
                            hashlib.file_digest(x, "sha256").digest(),
                            hashlib.file_digest(y, "sha256").digest(),
                        )
            validate(Path("Two-Worlds-Companion.zip"))

    def test_prompts_fixed(self):
        def decode(n):
            c = json.loads((ROOT / n).read_text())["cells"]
            s = "".join(c[1]["source"]).split("rows=json.loads(raw)")[0]
            ns = {}
            exec(s, ns)
            return ns["raw"]

        for f in ("TwoWorlds-Final.ipynb", "TwoWorlds-Replicate.ipynb"):
            if (ROOT / f).is_file():
                self.assertEqual(decode(f), decode("TwoWorlds-Controls.ipynb"))
