from __future__ import annotations

import re
from collections import Counter

from monitoring_system.core.models import DataContract, Dataset, Finding
from monitoring_system.utils.types import is_missing, to_float


class QualityRuleEngine:
    def evaluate(self, contract: DataContract, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []
        rules = contract.quality_rules
        row_count_rules = rules.get("row_count", {})
        if "min" in row_count_rules and len(dataset.rows) < row_count_rules["min"]:
            findings.append(Finding("quality.row_count_min", "critical", "Row count below minimum.", {"actual": len(dataset.rows)}))
        if "max" in row_count_rules and len(dataset.rows) > row_count_rules["max"]:
            findings.append(Finding("quality.row_count_max", "critical", "Row count above maximum.", {"actual": len(dataset.rows)}))

        for column in contract.schema:
            values = [row.get(column.name) for row in dataset.rows]
            if not values:
                continue
            null_rate = sum(1 for value in values if is_missing(value)) / len(values)
            allowed_null = rules.get("null_threshold", {}).get(column.name)
            if allowed_null is not None and null_rate > allowed_null:
                findings.append(Finding(
                    "quality.null_threshold",
                    "critical" if not column.nullable else "warning",
                    f"Column '{column.name}' null rate is above threshold.",
                    {"column": column.name, "actual": null_rate, "allowed": allowed_null},
                ))
            if column.unique:
                duplicates = [value for value, count in Counter(values).items() if not is_missing(value) and count > 1]
                if duplicates:
                    findings.append(Finding("quality.unique", "critical", f"Column '{column.name}' has duplicate values.", {"column": column.name, "sample": duplicates[:5]}))
            if column.min is not None or column.max is not None:
                numeric = [to_float(value) for value in values]
                for index, value in enumerate(numeric):
                    if value is None:
                        continue
                    if column.min is not None and value < column.min:
                        findings.append(Finding("quality.min", "warning", f"Column '{column.name}' has value below minimum.", {"row": index, "value": value, "min": column.min}))
                    if column.max is not None and value > column.max:
                        findings.append(Finding("quality.max", "warning", f"Column '{column.name}' has value above maximum.", {"row": index, "value": value, "max": column.max}))
            if column.pattern:
                pattern = re.compile(column.pattern)
                bad = [value for value in values if not is_missing(value) and not pattern.match(str(value))]
                if bad:
                    findings.append(Finding("quality.pattern", "warning", f"Column '{column.name}' has pattern violations.", {"column": column.name, "sample": bad[:5]}))
        return findings

