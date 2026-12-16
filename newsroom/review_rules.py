"""Additional abstention checks introduced after inspecting Direction 120."""

from decimal import Decimal
from direction import PATTERN, DOWN


def conflict(d, claim):
    if not d or d.get("kind") not in ("points", "relative"):
        return None
    phrases = PATTERN.findall(" ".join(claim.lower().split()))
    if len(phrases) != 1:
        return None
    verb, op, n, unit = phrases[0]
    sign = -1 if verb in DOWN else 1
    if Decimal(str(d["value"])) != sign * Decimal(n):
        return "The magnitude or direction in the headline conflicts with the extracted change. Verify the sign and amount."
    if (d["after"] - d["before"]) * sign <= 0:
        return "The stated direction differs from the two rates. Check the period order and wording."
    return None
