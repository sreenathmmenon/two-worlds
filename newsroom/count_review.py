"""Suggest type corrections for unquantified count comparisons. Always flag changes."""

from decimal import Decimal
import re, math
from proof import parse, solve

RATE = re.compile(r"(?<![\w.−-])(\d{1,3}(?:\.\d+)?)\s*%")
YEAR = re.compile(r"\b(?:in|for|during)\s+((?:19|20)\d{2})\b", re.I)
LIMIT = re.compile(
    r"\b(?:by|than\s+(?!in\b)|share|percentage|percent|rate|ratio|fraction|double\w*|hal\w*|twice|triple\w*|one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|thousand|million|billion|least|most|exactly|over|under|above|below|between|no|not|never|without|about|roughly|nearly|either|or|and|if|unless|could|may|might|will|would|caused|because|due|significant\w*)\b|[%?;]",
    re.I,
)
TREND = re.compile(
    r"\b(fewer|less|fell|declined|decreased|dropped|more|rose|grew|increased)\b", re.I
)


def candidate(raw, evidence, claim):
    try:
        obj = parse(raw)
        if not isinstance(obj, dict) or obj.get("kind") != "count":
            return None
        # Accept no implicit label or missing field. Preserve the model's order and operator.
        if set(obj) != {"kind", "before", "after", "early_n", "late_n", "op", "value"}:
            return None
        text = claim.lower()
        terms = TREND.findall(text)
        if (
            len(terms) != 1
            or LIMIT.search(text)
            or re.search(r"\d", YEAR.sub("", text))
        ):
            return None
        op = (
            "<"
            if terms[0] in {"less", "fewer", "fell", "declined", "decreased", "dropped"}
            else ">"
        )
        if obj["op"] != op:
            return None
        percentages = RATE.findall(evidence)
        if len(percentages) != 2 or [Decimal(v) for v in percentages] != [
            Decimal(str(obj[k])) for k in ("before", "after")
        ]:
            return None
        other = RATE.sub("", evidence)
        years = YEAR.findall(other)
        if len(years) not in (0, 2) or (years and years[0] >= years[1]):
            return None
        if re.search(
            r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|dozen|hundred|thousand|million|billion|same size|equal totals|unchanged)\b",
            YEAR.sub("", other),
            re.I,
        ):
            return None
        changes = []
        for i, field in enumerate(("early_n", "late_n")):
            if obj[field] is not None:
                if not years or str(obj[field]) != years[i]:
                    return None
                changes.append(
                    field + " matched an explicit year, not a supplied population."
                )
                obj[field] = None
        v = obj["value"]
        if v is not None:
            if type(v) not in (int, float) or not math.isfinite(v):
                return None
            changes.append(
                "The count comparison has no numerical threshold. Its value field must be null."
            )
            obj["value"] = None
        if not changes:
            return None
        return dict(facts=obj, decision=solve(obj), changes=changes, review=True)
    except (TypeError, ValueError, ArithmeticError, RecursionError, KeyError):
        return None
