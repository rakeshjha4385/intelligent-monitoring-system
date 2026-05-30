from __future__ import annotations

from monitoring_system.core.models import DataContract, Finding, PipelineMetadata


class SchemaDriftDetector:
    def detect(self, contract: DataContract, metadata: PipelineMetadata) -> list[Finding]:
        findings: list[Finding] = []
        expected = {column.name: column for column in contract.schema}
        actual = metadata.columns

        for name, column in expected.items():
            if name not in actual:
                severity = "critical" if column.required else "warning"
                findings.append(Finding(
                    check="schema.missing_column",
                    severity=severity,
                    message=f"Expected column '{name}' is missing.",
                    details={"column": name, "required": column.required},
                ))

        for name in sorted(set(actual) - set(expected)):
            findings.append(Finding(
                check="schema.new_column",
                severity="warning",
                message=f"New column '{name}' appeared in dataset.",
                details={"column": name, "actual_type": actual[name]},
            ))

        for name in sorted(set(actual) & set(expected)):
            expected_type = expected[name].type
            actual_type = actual[name]
            if not _compatible(expected_type, actual_type):
                findings.append(Finding(
                    check="schema.datatype_change",
                    severity="critical",
                    message=f"Column '{name}' type changed from {expected_type} to {actual_type}.",
                    details={"column": name, "expected": expected_type, "actual": actual_type},
                ))

        return findings


def _compatible(expected: str, actual: str) -> bool:
    if expected == actual:
        return True
    return expected == "float" and actual == "integer"

