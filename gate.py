"""Two Worlds editor. Keep model arithmetic conditional on visible facts."""

from proof import parse, solve, witness, YES, NO, MAYBE


def valid_shape(a):
    return (
        isinstance(a, dict)
        and set(a) == {"verdict", "rewrite", "worlds", "missing", "check"}
        and isinstance(a["worlds"], list)
        and all(isinstance(a[k], str) and a[k].strip() for k in ("check", "rewrite"))
        and (
            a["missing"] is None
            or isinstance(a["missing"], str)
            and a["missing"].strip()
        )
    )


def inspect_pair(raw_audit, raw_program):
    try:
        facts = parse(raw_program)
        decision = solve(facts)
    except (ValueError, ArithmeticError, KeyError, TypeError, RecursionError):
        return {"review": True, "reason": "Translation did not pass arithmetic checks"}
    status = "review"
    accepted = False
    try:
        audit = parse(raw_audit)
        if not valid_shape(audit):
            raise ValueError("Malformed audit")
        same = audit["verdict"] == decision["verdict"]
        if (
            same
            and decision["verdict"] == MAYBE
            and audit["missing"]
            and len(audit["worlds"]) == 2
        ):
            if [witness(facts, w) for w in audit["worlds"]] == [True, False]:
                decision["worlds"] = audit["worlds"]
                if facts["kind"] == "count":
                    l, r = decision["worlds"]
                    decision["check"] = (
                        f"At totals {l[0]}, {l[1]}, the counts are {l[2]}, {l[3]}. At totals {r[0]}, {r[1]}, they are {r[2]}, {r[3]}."
                    )
                accepted = True
        if same:
            status = "agreement"
        elif audit["verdict"] in (YES, NO, MAYBE):
            status = "disagreement"
    except (ValueError, ArithmeticError, KeyError, TypeError, RecursionError):
        pass
    return dict(
        review=status != "agreement",
        status=status,
        facts=facts,
        decision=decision,
        proof_source="Adaption A, verified"
        if accepted
        else "exact checker"
        if decision["verdict"] == MAYBE
        else "not needed",
    )
