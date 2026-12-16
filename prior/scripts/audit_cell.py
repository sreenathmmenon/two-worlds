"""Final cell of the private audit notebook, after executing the primary comparison."""

import zipfile


def audit_sample(run, tuned, tok, model_meta, meta, inputs):
    import hashlib
    import json
    from pathlib import Path

    sample_file = Path("audit-sample.json")
    assert (
        hashlib.sha256(sample_file.read_bytes()).hexdigest()
        == "11984182f28a01c42b0c48cdbece14401cd3524156a3baeba5436d30402d6637"
    )
    sample = json.loads(sample_file.read_text())
    audit_rows = [inputs[i] for i in sample["indices"]]
    assert len(audit_rows) == 90
    assert Path("tw-results.zip").is_file()
    print("Verifying proofs on 90 frozen prompts", flush=True)
    run(tuned, tok, model_meta, audit_rows, [], "audit", "adapted", batch=24)
    with tuned.disable_adapter():
        for condition, ex in [("plain", []), ("three", sample["demos"])]:
            run(tuned, tok, meta, audit_rows, ex, "audit", condition, batch=24)
    with zipfile.ZipFile("tw-audit.zip", "w", compression=zipfile.ZIP_DEFLATED) as z:
        for path in Path("results").glob("*-audit.*"):
            z.write(path, path.name)
    print("Audit bundle ready", flush=True)
