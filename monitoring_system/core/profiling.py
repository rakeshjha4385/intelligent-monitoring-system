from __future__ import annotations

from collections import Counter
from statistics import mean, pstdev
from typing import Any

from monitoring_system.core.models import Dataset
from monitoring_system.utils.types import is_missing, to_float


class Profiler:
    def profile(self, dataset: Dataset) -> dict[str, Any]:
        profile: dict[str, Any] = {"row_count": len(dataset.rows), "columns": {}}
        for column in dataset.columns:
            values = [row.get(column) for row in dataset.rows]
            numeric = [number for number in (to_float(value) for value in values) if number is not None]
            column_profile: dict[str, Any] = {
                "null_rate": sum(1 for value in values if is_missing(value)) / max(len(values), 1),
                "distinct_count": len(set(values)),
                "top_values": Counter(values).most_common(5),
            }
            if numeric:
                column_profile.update({
                    "mean": mean(numeric),
                    "stddev": pstdev(numeric) if len(numeric) > 1 else 0.0,
                    "min": min(numeric),
                    "max": max(numeric),
                    "histogram": histogram(numeric, bins=10),
                })
            profile["columns"][column] = column_profile
        return profile


def histogram(values: list[float], bins: int = 10) -> list[int]:
    if not values:
        return []
    low, high = min(values), max(values)
    if low == high:
        result = [0] * bins
        result[0] = len(values)
        return result
    width = (high - low) / bins
    counts = [0] * bins
    for value in values:
        index = min(int((value - low) / width), bins - 1)
        counts[index] += 1
    return counts

