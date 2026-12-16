"""Supplementary replay with an equal retry budget and trigger across all models."""

from forward_score import here, read, run, prepare
from reading import retry_prompt, usable
import json

folder = here / "second51"
tags = ("specialist", "plain", "three")


def selected(tag):
    queries = read(here / "forward51/prompts.jsonl")
    first = read(here / "forward51" / (tag + ".jsonl"))
    todo = []
    for r, a in zip(queries, first, strict=True):
        assert r["id"] == a["id"]
        if not usable(a["output"]):
            ev, cl = r["prompt"].split("\nEvidence: ", 1)[1].split("\nClaim: ")
            todo.append(dict(id=r["id"], prompt=retry_prompt(ev, cl)))
    return todo


if __name__ == "__main__":
    g = prepare()
    results = {}
    for tag in tags:
        pending = selected(tag)
        base = read(here / "forward51" / (tag + ".jsonl"))
        retry = read(folder / (tag + ".jsonl"))
        assert [r["id"] for r in pending] == [r["id"] for r in retry]
        index = {x["id"]: x for x in retry}
        revised = [index.get(x["id"], x) for x in base]
        totals = run(g, revised)["totals"]
        results[tag] = dict(retried=len(index), **totals)
    print(results)
    (folder / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
