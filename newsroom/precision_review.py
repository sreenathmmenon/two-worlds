"""Conservative structured review, layered over the frozen reading.py.

Never accepts malformed JSON. No IDs, tables, reference answers or retraining.
The model must supply the two rates, order, unit, and threshold magnitude (or the
direction of a count). Proposed edits are returned along with the raw text.
"""

from decimal import Decimal
import math
import re

from direction import DOWN, FLIP, OPS, PATTERN
from proof import parse, solve, validate
from reading import inspect, retry_prompt, usable
from verify import verify

FIELDS = {"kind", "before", "after", "early_n", "late_n", "op", "value"}
RATE = re.compile(r"(?<![\w.−-])(\d{1,3}(?:\.\d+)?)\s*(?:%|percent\b)", re.I)
YEAR = re.compile(r"\b(?:in|for|during)\s+((?:19|20)\d{2})\b", re.I)
FORBID = re.compile(
    r"\b(?:not|never|no|isn.t|didn.t|wasn.t|weren.t|cannot|can.t|could|may|might|should|will|would|"
    r"if|unless|or|and|except|but|about|around|nearly|approximately|roughly|almost|"
    r"projected|forecast|expected|estimated|likely|just|only|possibly|reportedly|"
    r"significant\w*|caused|because|despite|adjusted|double\w*|twice|half|halved|tripled|"
    r"at most|at least|under|over|above|below|exceed\w*|than|one|two|three|four|five|six|seven|"
    r"eight|nine|ten|dozen|hundred|thousand|million|billion|zero|none)\b|[^a-z -]",
    re.I,
)
TREND = re.compile(
    r"\b(more|fewer|rose|fell|increased|decreased|grew|shrank|declined|dropped)\b"
)
NONCOUNT = re.compile(
    r"\b(?:rate|share|ratio|fraction|percent\w*|proportion|less|by|without|average|per|mean|median|level|index|odds|chance|risk)\b"
)
SUBJECT = re.compile(
    r"(?:the |our )?(?:[a-z-]+ ){0,5}(?:share|rate|percentage|proportion)(?: (?:of|with|without|for) [a-z-]+(?: [a-z-]+){0,4})?"
)
BAD_EVIDENCE = re.compile(
    r"\d|[?;]|\b(?:same|equal|fixed|unchanged|constant|doubled|tripled|halved|total\w*|"
    r"zero|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|million|"
    r"billion|dozen|respectively|each|both|sample|cohort|panel|size|out of|rounded|"
    r"about|roughly|almost|nearly|at least|at most|approximately|estimated|not|never|"
    r"before|prior|previously|down from|up from|compared|versus|formerly|instead|"
    r"percentage point\w*|basis point\w*)\b",
    re.I,
)
ERRORS = (ArithmeticError, KeyError, ValueError, TypeError, RecursionError)


def grounded(obj, evidence):
    if type(obj) is not dict or set(obj) != FIELDS:
        return False
    if any(
        type(obj[k]) not in (int, float) or not 0 <= obj[k] <= 100
        for k in ("before", "after")
    ):
        return False
    rates = RATE.findall(evidence)
    if len(rates) != 2 or [Decimal(v) for v in rates] != [
        Decimal(str(obj[k])) for k in ("before", "after")
    ]:
        return False
    rest = RATE.sub(" ", evidence)
    if obj["kind"] in ("relative", "points"):
        rest = re.sub(
            r"\bno totals (?:were )?(?:given|reported|provided)\b", "", rest, flags=re.I
        )
        rest = re.sub(
            r"\baged? \d{1,3}(?: and (?:over|above)|[-–]\d{1,3})\b",
            "",
            rest,
            flags=re.I,
        )
    years = YEAR.findall(rest)
    if years and (len(years) != 2 or years[0] >= years[1]):
        return False
    return not BAD_EVIDENCE.search(YEAR.sub(" ", rest))


def count_direction(text):
    if FORBID.search(text) or NONCOUNT.search(text):
        return None
    terms = TREND.findall(text)
    if len(terms) != 1:
        return None
    word = terms[0]
    if word in ("more", "fewer"):
        if not re.fullmatch(r"(more|fewer) [a-z-]+(?: [a-z-]+){1,6}", text):
            return None
    elif not (
        text.endswith(" " + word)
        and re.search(r"\b(?:population|number|count|headcount|tally|total)\b", text)
    ):
        return None
    return (
        "<"
        if word in ("fewer", "fell", "decreased", "shrank", "declined", "dropped")
        else ">"
    )


def magnitude(text):
    # Only a direct, single predicate. "Without" may modify a noun in the subject.
    match = PATTERN.search(text)
    if not match:
        return None
    prefix = text[: match.start()].strip()
    if prefix.startswith("over this period, "):
        prefix = prefix[len("over this period, ") :]
    if not SUBJECT.fullmatch(prefix) or FORBID.search(prefix):
        return None
    if text[match.end() :] not in (
        "",
        " relative to the earlier level",
        " relative to its initial value",
    ):
        return None
    verb, comparison, n, unit = match.groups()
    if unit in ("point", "points"):
        return None
    decreasing = verb in DOWN
    amount = Decimal(n)
    if amount <= 0 or amount > 10**9:
        return None
    kind = "relative" if unit in ("%", "percent") else "points"
    operator = FLIP[OPS[comparison]] if decreasing else OPS[comparison]
    return kind, operator, -amount if decreasing else amount, comparison


def proposal(raw, evidence, claim):
    """Return a suggestion only with independent support for every modified slot."""
    try:
        d = parse(raw)
        if not grounded(d, evidence):
            return None
        text = " ".join(claim.lower().split()).removesuffix(".")
        changes = []
        if d["kind"] == "count":
            if d["op"] not in ("<", ">") or count_direction(text) != d["op"]:
                return None
            if d["value"] is not None:
                if type(d["value"]) not in (int, float) or not math.isfinite(
                    d["value"]
                ):
                    return None
                changes.append(
                    "Removed a threshold from an unquantified count comparison."
                )
            for field in ("early_n", "late_n"):
                if d[field] is not None:
                    if type(d[field]) is not int or d[field] <= 0:
                        return None
                    changes.append(
                        "Removed " + field + " because no total was supplied."
                    )
            d = dict(d, early_n=None, late_n=None, value=None)
        elif d["kind"] in ("points", "relative"):
            validate(d)
            parsed = magnitude(text)
            if not parsed or d["early_n"] is not None or d["late_n"] is not None:
                return None
            unit, op, amount, comparison = parsed
            if d["kind"] != unit or abs(Decimal(str(d["value"]))) != abs(amount):
                return None
            delta = Decimal(str(d["after"])) - Decimal(str(d["before"]))
            if Decimal(str(d["value"])) != amount:
                if delta * amount <= 0 or "hold" not in inspect(raw, evidence, claim):
                    return None
                changes.append(
                    f"Corrected the sign to {amount} from the explicit verb and direction of the two displayed rates."
                )
                d = dict(d, value=float(amount))
                if Decimal(str(d["value"])) != amount:
                    return None
            if delta * amount <= 0:
                if delta or OPS[comparison] not in (">", ">=") or d["op"] != op:
                    return None
                changes.append(
                    "Equal displayed rates contradict a strictly positive minimum change. Confirm display precision."
                )
            elif op != d["op"]:
                changes.append(
                    f"Interpreted “{comparison}” using the signed change. Compare {op} {amount}."
                )
                d = dict(d, op=op)
        if not changes:
            return None
        decision = solve(d)
        verify(d, decision)
        return dict(
            raw=raw,
            review=True,
            facts=d,
            decision=decision,
            changes=changes,
            notice="Proposed reading only. Check the periods, unit, comparison and population before use.",
        )
    except ERRORS:
        return None


def review(raw, evidence, claim, decode=None):
    """At most one retry on schema failure. Never choose a response using its verdict."""
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    if (
        not all(isinstance(x, str) for x in (raw, evidence, claim))
        or len(evidence) + len(claim) > 2000
    ):
        raise ValueError("Use one short evidence passage and claim.")
    first = proposal(raw, evidence, claim)
    if first:
        return first
    if usable(raw) or decode is None:
        return inspect(raw, evidence, claim)
    new = decode(retry_prompt(evidence, claim))
    result = proposal(new, evidence, claim) or inspect(new, evidence, claim)
    result["first_attempt"] = raw
    result["changes"].insert(
        0,
        "First response rejected. Retried once with the training instruction. Human review required.",
    )
    return result
