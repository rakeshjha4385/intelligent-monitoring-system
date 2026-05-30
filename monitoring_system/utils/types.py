from __future__ import annotations

from datetime import datetime
from typing import Any


def is_missing(value: Any) -> bool:
    return value is None or str(value).strip() == ""


def to_float(value: Any) -> float | None:
    if is_missing(value):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def infer_type(values: list[Any]) -> str:
    non_null = [value for value in values if not is_missing(value)]
    if not non_null:
        return "string"
    if all(str(value).isdigit() or _signed_int(str(value)) for value in non_null):
        return "integer"
    if all(to_float(value) is not None for value in non_null):
        return "float"
    if all(_looks_date(str(value)) for value in non_null):
        return "date"
    return "string"


def _signed_int(value: str) -> bool:
    return value.startswith("-") and value[1:].isdigit()


def _looks_date(value: str) -> bool:
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            datetime.strptime(value, fmt)
            return True
        except ValueError:
            continue
    return False

