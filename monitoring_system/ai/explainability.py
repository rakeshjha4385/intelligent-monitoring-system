from __future__ import annotations

from monitoring_system.core.models import Finding, MonitoringRun


class ExplainabilityEngine:
    def explain(self, run: MonitoringRun) -> str:
        if not run.findings:
            return "No drift or quality issue detected. Pipeline output is within expected contract and baseline behavior."
        severe = [finding for finding in run.findings if finding.severity in {"critical", "high"}]
        first = severe[0] if severe else run.findings[0]
        return (
            f"Primary issue: {first.message} "
            f"Check={first.check}. Impact: downstream consumers of {run.dataset} may receive unreliable data. "
            "Recommended action: inspect source change, verify contract evolution, and rerun validation after remediation."
        )


class ConversationAI:
    def answer(self, question: str, run: MonitoringRun) -> str:
        question_lower = question.lower()
        if "why" in question_lower or "root" in question_lower:
            return ExplainabilityEngine().explain(run)
        if "status" in question_lower:
            return f"Run {run.run_id} finished with status {run.status} and {len(run.findings)} findings."
        return "I can explain root cause, status, impact, and recommended next action for the latest monitoring run."

