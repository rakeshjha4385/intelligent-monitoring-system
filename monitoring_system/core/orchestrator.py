from __future__ import annotations

import uuid
from datetime import datetime, timezone

from monitoring_system.ai.explainability import ExplainabilityEngine
from monitoring_system.connectors.base import DataConnector
from monitoring_system.core.models import MonitoringRun
from monitoring_system.core.profiling import Profiler
from monitoring_system.detectors.anomaly import AnomalyDetector
from monitoring_system.detectors.drift import DriftDetector
from monitoring_system.detectors.quality import QualityRuleEngine
from monitoring_system.detectors.schema_drift import SchemaDriftDetector
from monitoring_system.observability.alerts import AlertSink
from monitoring_system.registry.metadata_registry import MetadataRegistry
from monitoring_system.remediation.engine import RemediationEngine


class MonitoringOrchestrator:
    def __init__(
        self,
        connector: DataConnector,
        registry: MetadataRegistry,
        alert_sink: AlertSink,
    ) -> None:
        self.connector = connector
        self.registry = registry
        self.alert_sink = alert_sink
        self.profiler = Profiler()
        self.schema_detector = SchemaDriftDetector()
        self.quality = QualityRuleEngine()
        self.drift = DriftDetector()
        self.anomaly = AnomalyDetector()
        self.explainer = ExplainabilityEngine()
        self.remediation = RemediationEngine()

    def run_once(self, contract, data_uri: str, baseline_uri: str | None = None) -> MonitoringRun:
        started = datetime.now(timezone.utc).isoformat()
        dataset = self.connector.read_dataset(contract.dataset, data_uri)
        metadata = self.connector.discover_metadata(dataset, contract.pipeline)
        self.registry.upsert_metadata(metadata)

        findings = []
        findings.extend(self.schema_detector.detect(contract, metadata))
        findings.extend(self.quality.evaluate(contract, dataset))
        current_profile = self.profiler.profile(dataset)
        baseline_profile = {}
        if baseline_uri:
            baseline = self.connector.read_dataset(f"{contract.dataset}_baseline", baseline_uri)
            baseline_profile = self.profiler.profile(baseline)
            findings.extend(self.drift.detect(baseline_profile, current_profile, contract.drift_rules))
        findings.extend(self.anomaly.detect(dataset))

        status = _status(findings)
        metrics = {
            "metadata": metadata.__dict__,
            "current_profile": current_profile,
            "baseline_profile": baseline_profile,
        }
        run = MonitoringRun(
            run_id=str(uuid.uuid4()),
            contract_id=contract.contract_id,
            dataset=contract.dataset,
            pipeline=contract.pipeline,
            status=status,
            findings=findings,
            metrics=metrics,
            started_at=started,
            finished_at=datetime.now(timezone.utc).isoformat(),
        )
        run.metrics["explanation"] = self.explainer.explain(run)
        run.metrics["remediation_plan"] = self.remediation.plan(run)
        self.registry.save_run(run)
        self.alert_sink.send(run, findings)
        return run


def _status(findings) -> str:
    severities = {finding.severity for finding in findings}
    if "critical" in severities:
        return "FAIL"
    if findings:
        return "WARN"
    return "PASS"

