from __future__ import annotations

from monitoring_system.core.models import Finding, MonitoringRun


class RemediationEngine:
    def plan(self, run: MonitoringRun) -> list[str]:
        actions: list[str] = []
        checks = {finding.check for finding in run.findings}
        if "schema.missing_column" in checks or "schema.datatype_change" in checks:
            actions.append("Hold downstream publish and notify data owner for contract review.")
        if "schema.new_column" in checks:
            actions.append("Create provisional contract version and profile new column.")
        if any(check.startswith("drift.") for check in checks):
            actions.append("Open drift investigation and compare against recent source/process changes.")
        if any(check.startswith("anomaly.") for check in checks):
            actions.append("Quarantine anomalous rows for manual review or replay pipeline from clean checkpoint.")
        if not actions:
            actions.append("No remediation required.")
        return actions

