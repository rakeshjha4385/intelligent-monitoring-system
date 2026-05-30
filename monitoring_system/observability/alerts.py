from __future__ import annotations

from monitoring_system.core.models import Finding, MonitoringRun


class AlertSink:
    def send(self, run: MonitoringRun, findings: list[Finding]) -> None:
        raise NotImplementedError


class ConsoleAlertSink(AlertSink):
    def send(self, run: MonitoringRun, findings: list[Finding]) -> None:
        if not findings:
            print(f"[OK] {run.dataset}: no alerts")
            return
        print(f"[ALERT] {run.dataset} status={run.status} findings={len(findings)}")
        for finding in findings:
            print(f" - {finding.severity.upper()} {finding.check}: {finding.message}")


class CompositeAlertSink(AlertSink):
    def __init__(self, sinks: list[AlertSink]) -> None:
        self.sinks = sinks

    def send(self, run: MonitoringRun, findings: list[Finding]) -> None:
        for sink in self.sinks:
            sink.send(run, findings)

