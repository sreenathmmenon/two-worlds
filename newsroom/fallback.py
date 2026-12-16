"""Keep every model answer. A failed first translation always triggers review."""

from gate import inspect_pair


def select_reading(raw, primary, translator, backup=None):
    result = inspect_pair(raw, primary)
    if "facts" not in result and backup is not None:
        alternate = backup()
        second = inspect_pair(raw, alternate)
        if "facts" in second:
            return dict(
                second,
                audit=raw,
                translation=alternate,
                translator="independent",
                rejected_specialist=primary,
                fallback_reason=result["reason"],
            )
        result["failed_secondary"] = alternate
    return dict(result, audit=raw, translation=primary, translator=translator)
