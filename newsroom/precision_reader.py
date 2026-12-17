"""Optional strict seven-field stop and independent source-order verification."""

from decimal import Decimal
import calendar, json, re
from precision_review import review as core, grounded, magnitude, ERRORS
from reading import inspect, usable
from proof import parse, validate

N = r"(\d{1,3}(?:\.\d+)?)"
Y = r"((?:19|20)\d\d)"
P = r"(\d{4}(?:[-–]\d{2})?|Q[1-4])"
MONTHS = list(calendar.month_name)
M = "(" + Y[1:-1] + "|" + "|".join(MONTHS[1:]) + ")"
TABLE = re.compile(
    r"\|\s*Period\s*\|[^|\n%]+\(%\)\s*\|\n\|[-: ]+\|[-: ]+\|\n"
    + (r"\| *" + P + r" *\| *" + N + r" *\|\n?") * 2
)
LEDGER = re.compile(
    r"From the "
    + M
    + r" ledger, "
    + N
    + r"% [a-zA-Z -]+ \(volume (unknown|\d+)\)\. For comparison, the "
    + M
    + r" entry reads "
    + N
    + r"% \(volume (unknown|\d+)\)\."
)
PAIRED = re.compile(
    r"[^%\n]+? "
    + N
    + r"% in "
    + P
    + r", (?:compared with|versus) "
    + N
    + r"% (?:back )?in "
    + P
    + r"\.(?:\s+(?:Only the displayed rates are supplied|The two population totals are withheld)\. Treat (?:them|the displayed rates) as exact(?: for this exercise)?\.)?"
)


def periods(period):
    if period in MONTHS:
        return "month", MONTHS.index(period), MONTHS.index(period)
    if period.startswith("Q"):
        return "quarter", int(period[1]), int(period[1])
    start = int(period[:4])
    end = start if len(period) == 4 else start // 100 * 100 + int(period[-2:])
    if end < start:
        raise ValueError("ambiguous year range")
    return "year", start, end


def chronological(text):
    """Only two dated observations. Neither a bare number nor the model establishes order."""
    table = TABLE.fullmatch(text.strip())
    ledger = LEDGER.fullmatch(text.strip())
    pair = PAIRED.fullmatch(text.strip())
    a = b = None
    if table:
        t, x, u, y = table.groups()
    elif ledger:
        t, x, a, u, y, b = ledger.groups()
        a = None if a == "unknown" else int(a)
        b = None if b == "unknown" else int(b)
    elif pair:
        x, t, y, u = pair.groups()
        if re.search(
            r"\b(?:not|never|about|around|roughly|projected|estimated|total|sample|out of)\b",
            text,
            re.I,
        ):
            return None
    else:
        return None
    left, right = periods(t), periods(u)
    if left[0] != right[0]:
        return None
    if left[2] < right[1]:
        return x, y, a, b, left[0]
    if right[2] < left[1]:
        return y, x, b, a, left[0]
    return None


def unlock(result, evidence, claim):
    held = result.get("hold", "").startswith("Check the two displayed percentages")
    if not held and ("facts" not in result or not PAIRED.fullmatch(evidence.strip())):
        return result
    try:
        order = chronological(evidence)
        if not order:
            return result
        x, y, a, b, basis = order
        raw = result["raw"]
        d = parse(raw)
        validate(d)
        expected = (Decimal(x), Decimal(y), a, b)
        actual = (
            Decimal(str(d["before"])),
            Decimal(str(d["after"])),
            d["early_n"],
            d["late_n"],
        )
        swap = False
        if actual != expected:
            if (
                not PAIRED.fullmatch(evidence.strip())
                or a is not None
                or b is not None
                or actual != (expected[1], expected[0], None, None)
                or result.get("facts", d) != d
                or re.search(
                    r"\b(?:not|never|about|approximately|if|unless|previously|before|prior|compared|versus)\b|[?;]",
                    claim,
                    re.I,
                )
            ):
                return result
            if d["kind"] == "count":
                direction = re.fullmatch(
                    r"The (?:total |absolute )?number of [\w .,–-]+ (increased|decreased)\.",
                    claim,
                )
                if not direction or d["op"] != (
                    ">" if direction[1] == "increased" else "<"
                ):
                    return result
            else:
                m = re.fullmatch(
                    r"The share (increased|decreased) by (\d+(?:\.\d+)?)( percentage points?|%)(?: relative to (\d{4}(?:[-–]\d{2})?))?\.",
                    claim,
                )
                if (
                    not m
                    or d["op"] != "="
                    or d["kind"] != ("relative" if m[3] == "%" else "points")
                    or Decimal(str(d["value"]))
                    != Decimal(m[2]) * (1 if m[1] == "increased" else -1)
                ):
                    return result
                if m[4] and periods(m[4]) != min(
                    periods(v)
                    for v in PAIRED.fullmatch(evidence.strip()).groups()[1::2]
                ):
                    return result
            d = dict(d, before=d["after"], after=d["before"])
            swap = True
        if not swap and not held:
            return result
        normalized = inspect(json.dumps(d), f"{x}% then {y}%.", claim)
        normalized["raw"] = raw
        if "hold" in normalized or normalized["facts"] != d:
            return result
        note = f"Verified {basis} order, both rates and any supplied volumes."
        if swap:
            note += " Reordered the two supplied rates by date."
        if basis != "year":
            note += " Confirm a single calendar year."
        normalized["changes"] = result["changes"] + [note]
        if "first_attempt" in result:
            normalized["first_attempt"] = result["first_attempt"]
        return normalized
    except ERRORS:
        return result


def complete_prefix(raw):
    if len(raw) > 3000:
        return None
    head, sep, tail = raw.partition(',"value":')
    if not sep:
        return None
    boundary = re.match(
        r'(-?\d+(?:\.\d+)?),"(?:kind|before|after|op|value|early_n|late_n)":', tail
    )
    if not boundary:
        return None
    limited = head + sep + boundary[1] + "}"
    return limited


def ordered_change(raw, evidence, claim):
    """Cross-check an explicitly dated or tabulated magnitude even if printed newest first."""
    try:
        order = chronological(evidence)
        if not order or order[2:4] != (None, None) or order[4] != "year":
            return None
        spec = magnitude(" ".join(claim.lower().split()).removesuffix("."))
        if not spec:
            return None
        x, y = map(Decimal, order[:2])
        if (y - x) * spec[2] <= 0:
            return None
        prefix = complete_prefix(raw) if not usable(raw) else raw
        if prefix is None:
            return None
        d = parse(prefix)
        validate(d)
        if (
            d["kind"] != spec[0]
            or d["early_n"] is not None
            or d["late_n"] is not None
            or abs(Decimal(str(d["value"]))) != abs(spec[2])
            or sorted([Decimal(str(d["before"])), Decimal(str(d["after"]))])
            != sorted([x, y])
        ):
            return None
        swapped = Decimal(str(d["before"])) != x
        if swapped:
            d = dict(d, before=d["after"], after=d["before"])
        result = core(json.dumps(d), f"{x}% then {y}%.", claim)
        if (
            "hold" in result
            or result["facts"]["op"] != spec[1]
            or Decimal(str(result["facts"]["value"])) != spec[2]
        ):
            return None
        result["raw"] = raw
        if prefix != raw:
            result["bounded"] = prefix
            result["changes"].insert(
                0, "Closed the verified seven-field prefix before a repeated field."
            )
        if (
            swapped
            or TABLE.fullmatch(evidence.strip())
            or "hold" in inspect(prefix, evidence, claim)
        ):
            result["changes"].insert(
                0,
                "Used explicit year labels to verify chronological order and both rates.",
            )
        return result
    except ERRORS:
        return None


def bounded(raw, evidence, claim):
    """Close a complete flat prefix before a repeated key. Never decode a duplicate-key object."""
    if len(raw) > 3000 or usable(raw):
        return None
    try:
        limited = complete_prefix(raw)
        if limited is None:
            return None
        d = parse(limited)
        validate(d)
        if (
            d["kind"] != "points"
            or d["early_n"] is not None
            or d["late_n"] is not None
            or not grounded(d, evidence)
        ):
            return None
        spec = magnitude(" ".join(claim.lower().split()).removesuffix("."))
        if not spec or spec[0] != "points" or spec[2] != Decimal(str(d["value"])):
            return None
        if (Decimal(str(d["after"])) - Decimal(str(d["before"]))) * spec[2] <= 0:
            return None
        result = core(limited, evidence, claim)
        if "hold" in result or result["facts"]["op"] != spec[1]:
            return None
        result["bounded"] = limited
        result["raw"] = raw
        result["changes"].insert(
            0,
            "Rejected repeated fields. Closed the complete seven-field prefix and independently checked the two rates, unit, sign, comparison and threshold.",
        )
        return result
    except ERRORS:
        return None


def review(raw, evidence, claim, decode=None):
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    if (
        not all(isinstance(x, str) for x in (raw, evidence, claim))
        or len(evidence) + len(claim) > 2000
    ):
        raise ValueError("Use one short claim and excerpt.")
    result = ordered_change(raw, evidence, claim)
    if result:
        return result
    result = bounded(raw, evidence, claim) or core(raw, evidence, claim, decode)
    if "first_attempt" in result:
        retry = ordered_change(result["raw"], evidence, claim) or bounded(
            result["raw"], evidence, claim
        )
        if retry:
            retry["first_attempt"] = raw
            retry["changes"].insert(0, result["changes"][0])
            return retry
    return unlock(result, evidence, claim)
