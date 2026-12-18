"""Input-only comparator developed with knowledge of the task and date formats."""

import re


def rule(e, c):
    rates = [float(v) for v in re.findall(r"(\d+(?:\.\d+)?)\s*%", e)]
    if len(rates) != 2:
        return None
    if re.search(r"%[^%]*\bfrom\b[^%]*%", e, re.I):
        rates.reverse()
    ns = [int(v.replace(",", "")) for v in re.findall(r"\b\d{1,3}(?:,\d{3})+\b", e)]
    if len(ns) not in (0, 2):
        return None
    if re.search(r"now.{0,20}\bpreviously\b", e, re.I):
        ns.reverse()
    direction = (
        1
        if re.search(
            r"\b(rose|rise|grew|higher|up|more people|increased|increase|larger|above)\b",
            c,
            re.I,
        )
        else -1
        if re.search(
            r"\b(fell|fall|shrank|lower|down|fewer|decreased|decrease|smaller|below|declined)\b",
            c,
            re.I,
        )
        else 0
    )
    that = re.search(
        r"(\d+(?:\.\d+)?)\s*(%|percent(?:age)? points?|percent|pp)", c, re.I
    )
    kind = (
        "count"
        if not that
        else "points"
        if "point" in that[2].lower() or that[2].lower() == "pp"
        else "relative"
    )
    if not direction:
        return None
    op = ">" if direction > 0 else "<"
    if that and not re.search("more than|over |exceed|greater than", c, re.I):
        op = "="
    return dict(
        kind=kind,
        before=rates[0],
        after=rates[1],
        early_n=ns[0] if ns else None,
        late_n=ns[1] if ns else None,
        op=op,
        value=direction * float(that[1]) if that else None,
    )
