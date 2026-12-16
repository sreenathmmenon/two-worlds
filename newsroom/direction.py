"""Resolve the sign of an explicitly stated *magnitude* of change.

Only replace a comparison when the model already got unit, sign and threshold.
No evidence, outcome, or reference program is an input to the language rule.
"""

import re
from decimal import Decimal

UP = (
    "rose",
    "increased",
    "grew",
    "climbed",
    "jumped",
    "rise",
    "growth",
    "increase",
    "gain",
)
DOWN = (
    "fell",
    "dropped",
    "decreased",
    "declined",
    "shrank",
    "fell back",
    "drop",
    "fall",
    "decline",
    "decrease",
    "reduction",
)
OPS = {
    "more than": ">",
    "over": ">",
    "greater than": ">",
    "above": ">",
    "exceeding": ">",
    "less than": "<",
    "under": "<",
    "below": "<",
    "fewer than": "<",
    "at least": ">=",
    "no less than": ">=",
    "at most": "<=",
    "no more than": "<=",
    "exactly": "=",
}
FLIP = {">": "<", "<": ">", ">=": "<=", "<=": ">=", "=": "="}


def alternatives(words):
    return "|".join(map(re.escape, sorted(words, key=len, reverse=True)))


PATTERN = re.compile(
    r"\b("
    + alternatives(UP + DOWN)
    + r")\s+(?:(?:of|by|was)\s+)?("
    + alternatives(OPS)
    + r")\s+(\d+(?:\.\d+)?)\s*(percentage points?\b|points?\b|pp\b|percent\b|%)"
)


def resolve(d, claim):
    if not isinstance(d, dict) or d.get("kind") not in ("points", "relative"):
        return d, None
    text = " ".join(claim.lower().split())
    if re.search(
        r"\b(?:not|never|without|almost|roughly|approximately|about|around|or|and|if|unless|didn.t|won.t|could|may|might)\b|[?;]",
        text,
    ):
        return d, None
    matches = PATTERN.findall(text)
    if len(matches) != 1 or len(re.findall(r"\d+(?:\.\d+)?", text)) != 1:
        return d, None
    verb, comparison, n, unit = matches[0]
    negative = verb in DOWN
    expected = "relative" if unit in ("%", "percent") else "points"
    value = Decimal(n) * (-1 if negative else 1)
    if d["kind"] != expected or Decimal(str(d["value"])) != value:
        return d, None
    op = FLIP[OPS[comparison]] if negative else OPS[comparison]
    if d["op"] == op:
        return d, None
    info = dict(
        original=d["op"],
        corrected=op,
        phrase=f"{verb} {comparison} {n} {unit}",
        explanation=f"The headline compares the size of a {'fall' if negative else 'rise'}. The signed change must satisfy {op} {value}.",
    )
    return dict(d, op=op), info


def recheck(result, claim):
    from proof import dumps
    from gate import inspect_pair

    program, explanation = resolve(result.get("facts"), claim)
    if explanation:
        update = inspect_pair(result["audit"], dumps(program))
        result = dict(result, **update, direction=explanation, review_required=True)
    return result
