"""One review path for the standalone adapter. Keep the unmodified generation."""

import re
from decimal import Decimal
from proof import solve, parse
from count_review import candidate
from direction import resolve
from review_rules import conflict
from verify import verify


def inspect(raw, evidence, claim):
    changes = []
    report = dict(raw=raw, review=True, changes=changes)
    try:
        proposal = candidate(raw, evidence, claim)
        if proposal:
            facts = proposal["facts"]
            changes.extend(proposal["changes"])
        else:
            facts = parse(raw)
        solve(facts)
        if facts["kind"] != "overlap":
            rates = re.findall(
                r"(?<![.\d−-])(\d{1,3}(?:\.\d+)?)\s*(?:%|percent\b)", evidence, re.I
            )
            if len(rates) != 2 or [Decimal(x) for x in rates] != [
                Decimal(str(facts[k])) for k in ("before", "after")
            ]:
                return dict(
                    report,
                    hold="Check the two displayed percentages and their chronological order.",
                )
        facts, rule = resolve(facts, claim)
        if rule:
            changes.append(rule["explanation"])
        reason = conflict(facts, claim)
        if reason:
            return dict(report, hold=reason)
        result = solve(facts)
        verify(facts, result)
        return dict(
            report,
            facts=facts,
            decision=result,
            notice="Conditional calculation. Check the dates, population totals, units and comparison before use.",
        )
    except (
        AssertionError,
        ArithmeticError,
        KeyError,
        ValueError,
        TypeError,
        RecursionError,
    ):
        return dict(
            report, hold="No reliable calculation. Check the interpretation manually."
        )


def retry_prompt(evidence, claim):
    from pathlib import Path
    import hashlib

    path = Path(__file__).resolve().parent
    source = path / "training-prompt.txt"
    if not source.is_file():
        source = path / "retry/training-prompt.txt"
    text = source.read_bytes()
    assert (
        hashlib.sha256(text).hexdigest()
        == "8f2c6e7011005777590b32ccaa0ab45d4635f4a8d92c5f5ef1f5fffdd19b4b11"
    )
    return text.decode() + "\nEvidence: " + evidence + "\nClaim: " + claim


def usable(text):
    try:
        solve(parse(text))
        return True
    except (TypeError, KeyError, ValueError, ArithmeticError, RecursionError):
        return False


def review_reading(raw, evidence, claim, decode):
    if usable(raw):
        return inspect(raw, evidence, claim)
    second = decode(retry_prompt(evidence, claim))
    r = inspect(second, evidence, claim)
    r["first_attempt"] = raw
    r["changes"].insert(
        0,
        "First translation rejected. The same adapter retried once with its training prompt. Human review required.",
    )
    return r


def review_desk(reader, evidence, claim):
    from proof import AUDIT, SCHEMA
    from fallback import select_reading

    suffix = "\nEvidence: " + evidence + "\nClaim: " + claim
    original = reader.decode("specialist", SCHEMA + suffix, 160)
    chosen = original
    retried = not usable(original)
    if retried:
        chosen = reader.decode("specialist", retry_prompt(evidence, claim), 160)
    audit = reader.decode(
        "adaption",
        AUDIT + "[earlier total, later total, earlier count, later count]." + suffix,
        320,
    )
    backup = None
    if "independent" in reader.layers:

        def backup():
            return reader.decode("independent", SCHEMA + suffix, 160)

    out = select_reading(audit, chosen, "specialist", backup)
    if retried:
        out["first_attempt"] = original
    out["hashes"] = reader.names
    return out
