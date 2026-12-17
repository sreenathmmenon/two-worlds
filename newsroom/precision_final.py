"""Extra check for an explicit comparison of numbers of people across two named years."""

import json, re, math
from decimal import Decimal
from precision_reader import review as previous
from precision_review import ERRORS, FIELDS
from proof import parse
from reading import inspect

YEAR = r"((?:19|20)\d\d)"
PERCENT = r"(\d{1,3}(?:\.\d+)?)%"
CLAIM = re.compile(
    r"[a-z -]+? (?:were|are) (more|less) numerous in "
    + YEAR
    + r" than in "
    + YEAR
    + r"\.?",
    re.I,
)
PAIR = re.compile(
    r"[a-z ,'-]+?"
    + PERCENT
    + r" [a-z '-]+? in "
    + YEAR
    + r", (?:compared with|versus) "
    + PERCENT
    + r" in "
    + YEAR
    + r"\.?",
    re.I,
)
UNSAFE = re.compile(
    r"\b(?:never|no|not|if|unless|approximately|about|might|roughly|almost|nearly|could|estimated|either|or|sample|both|each|same|equal|fixed|unchanged|total\w*|one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|thousand|million|billion|doubled|tripled|halved)\b",
    re.I,
)


def dated(raw, evidence, claim):
    text = CLAIM.fullmatch(claim.strip())
    rates = PAIR.fullmatch(evidence.strip())
    if not text or not rates or UNSAFE.search(evidence + " " + claim):
        return None
    trend, late, early = text.groups()
    x, t, y, u = rates.groups()
    if early >= late or {t, u} != {late, early}:
        return None
    order = {t: Decimal(x), u: Decimal(y)}
    try:
        d = parse(raw)
        if (
            type(d) is not dict
            or set(d) != FIELDS
            or d["kind"] != "count"
            or d["op"] != (">" if trend.lower() == "more" else "<")
        ):
            return None
        if any(d[k] is not None for k in ["early_n", "late_n"]):
            return None
        if any(type(d[k]) not in (int, float) for k in ["before", "after"]):
            return None
        if d["value"] is not None and (
            type(d["value"]) not in (int, float) or not math.isfinite(d["value"])
        ):
            return None
        if sorted(order.values()) != sorted(
            Decimal(str(d[k])) for k in ("before", "after")
        ):
            return None
        changes = []
        if order[early] != Decimal(str(d["before"])):
            changes.append(
                "Ordered the two rates by the years in both the evidence and the claim."
            )
        if d["value"] is not None:
            changes.append(
                "Removed a numeric threshold from a comparison of how numerous the two groups were."
            )
        if not changes:
            return None
        p = dict(d, before=float(order[early]), after=float(order[late]), value=None)
        result = inspect(json.dumps(p), f"{order[early]}% then {order[late]}%.", claim)
        if (
            result.get("facts") != p
            or result["decision"]["verdict"] != "INSUFFICIENT"
            or len(result["decision"]["worlds"]) != 2
        ):
            return None
        result.update(raw=raw, changes=changes)
        return result
    except ERRORS:
        return None


def review(raw, evidence, claim, decode=None):
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    if (
        all(isinstance(x, str) for x in (raw, evidence, claim))
        and len(evidence) + len(claim) <= 2000
    ):
        result = dated(raw, evidence, claim)
        if result:
            return result
    return previous(raw, evidence, claim, decode)
