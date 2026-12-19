"""Rebuild the stand-alone race desk and the recorded metrics. No model calls."""
import csv
import json
from score_grid import HERE, ROWS, SEASON, results, metrics

NAMES = {
    "specialist": "Two Worlds",
    "plain": "Plain Qwen",
    "three": "Qwen · 3 mixed examples",
    "matched": "Qwen · 3 overlap examples",
    "rules": "Purpose-built parser",
    "repeat1": "Adaption rerun 1",
    "repeat2": "Adaption rerun 2",
    "repeat17121": "Colab seed 17121",
    "repeat17122": "Colab seed 17122",
}
COLUMNS = ["complete", "exact", "correct", "justified", "unsupported", "invalid"]


def render(directory=HERE, preview=False):
    names, totals, primary, additional = {}, [], [], []
    cases = {r["id"]: dict(**r, answers={}) for r in ROWS}
    for key, name in NAMES.items():
        if key != "rules" and preview and not (directory / (key + "-first.jsonl")).exists():
            continue
        if key != "rules" and preview and len((directory / (key + "-first.jsonl")).read_text().splitlines()) < 72:
            continue
        names[key] = name
        rs = results(ROWS, key, directory)
        m = metrics(rs)
        totals.append(dict(reader=name, **m))
        body = additional if key.startswith("repeat") else primary
        tag = ' class="best"' if key == "specialist" else ""
        cells = "".join(f"<td>{m[c]}</td>" for c in COLUMNS)
        body.append(f'<tr{tag}><th scope="row">{name}</th>{cells}</tr>')
        for x in rs:
            cases[x["id"]]["answers"][key] = x
    assert totals[0]["exact"] == 72 and totals[0]["complete"] == 24 and totals[0]["unsupported"] == 0
    assert next(x for x in totals if x["reader"] == NAMES["three"])["complete"] == 23
    if not preview:
        assert len(names) == 9
    events = []
    with (HERE / "cross.csv").open() as src:
        for race, other in zip(SEASON, csv.DictReader(src), strict=True):
            i = race["round"]
            assert str(i) == other["round"]
            assert (other["agree"] == "True") == (i != 22)
            api = f"https://api.jolpi.ca/ergast/f1/2025/{i}/results.json"
            events.append(dict(**race, race=other["race"], grid=other["grid"], api=api))
    data = json.dumps(dict(names=names, cases=cases, events=events), ensure_ascii=False,
                      separators=(",", ":")).replace("<", "\\u003c")
    note = ("Two Worlds matched the dedicated parser and task-specific prompting on every question, with no examples in its own prompt. "
            "Mixed prompting came within one verdict. A fixed results feed is a good use for rules. "
            "The same adapter also reads rates, relative changes and count claims.")
    page = (HERE / "page.tpl").read_text().replace("PRIMARY_TABLE", "".join(primary))
    page = page.replace("REPEAT_TABLE", "".join(additional)).replace("PRIMARY_NOTE", note)
    page = page.replace("REPLAY_DATA", data)
    return page, totals


if __name__ == "__main__":
    html, rows = render()
    (HERE.parent / "grid.html").write_text(html)
    with (HERE / "results.csv").open("w", newline="") as dest:
        writer = csv.DictWriter(dest, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
