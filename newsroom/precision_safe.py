"""Local inference guard added after the external comparison. Keep frozen scores intact."""

from precision_final import review as reviewed
from precision_review import magnitude
from reading import inspect


def review(raw, evidence, claim, decode=None):
    result = reviewed(raw, evidence, claim, decode)
    if "facts" not in result:
        return result
    spec = magnitude(" ".join(claim.lower().split()).removesuffix("."))
    if (
        spec
        and result["facts"]["kind"] != spec[0]
        and "hold" in inspect(result["raw"], evidence, claim)
    ):
        result.pop("facts")
        result.pop("decision")
        result.pop("notice", None)
        result["hold"] = (
            "The unit in the model output differs from the explicit unit in the claim. Verify the measurement before proceeding."
        )
    return result
