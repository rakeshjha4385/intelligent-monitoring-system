from __future__ import annotations

import math

from monitoring_system.core.models import Finding


class DriftDetector:
    def detect(self, baseline_profile: dict, current_profile: dict, rules: dict) -> list[Finding]:
        findings: list[Finding] = []
        baseline_columns = baseline_profile.get("columns", {})
        current_columns = current_profile.get("columns", {})
        for column in sorted(set(baseline_columns) & set(current_columns)):
            base_hist = baseline_columns[column].get("histogram")
            curr_hist = current_columns[column].get("histogram")
            if not base_hist or not curr_hist:
                continue
            psi_value = psi(base_hist, curr_hist)
            kl_value = kl_divergence(base_hist, curr_hist)
            js_value = js_divergence(base_hist, curr_hist)
            ks_value = ks_statistic(base_hist, curr_hist)
            metrics = {"psi": psi_value, "kl": kl_value, "js": js_value, "ks": ks_value}
            if psi_value >= rules.get("psi_fail", 0.25):
                findings.append(Finding("drift.psi", "critical", f"Column '{column}' has severe population stability drift.", {"column": column, **metrics}))
            elif psi_value >= rules.get("psi_warn", 0.1):
                findings.append(Finding("drift.psi", "warning", f"Column '{column}' has population stability drift.", {"column": column, **metrics}))
            if kl_value >= rules.get("kl_warn", 0.1):
                findings.append(Finding("drift.kl", "warning", f"Column '{column}' has KL-divergence drift.", {"column": column, **metrics}))
            if js_value >= rules.get("js_warn", 0.08):
                findings.append(Finding("drift.js", "warning", f"Column '{column}' has JS-divergence drift.", {"column": column, **metrics}))
            if ks_value >= rules.get("ks_warn", 0.2):
                findings.append(Finding("drift.ks", "warning", f"Column '{column}' has KS-style distribution drift.", {"column": column, **metrics}))
        return findings


def _probabilities(counts: list[int], epsilon: float = 1e-6) -> list[float]:
    total = sum(counts) + epsilon * len(counts)
    return [(count + epsilon) / total for count in counts]


def psi(expected: list[int], actual: list[int]) -> float:
    p = _probabilities(expected)
    q = _probabilities(actual)
    return sum((q_i - p_i) * math.log(q_i / p_i) for p_i, q_i in zip(p, q))


def kl_divergence(expected: list[int], actual: list[int]) -> float:
    p = _probabilities(expected)
    q = _probabilities(actual)
    return sum(p_i * math.log(p_i / q_i) for p_i, q_i in zip(p, q))


def js_divergence(expected: list[int], actual: list[int]) -> float:
    p = _probabilities(expected)
    q = _probabilities(actual)
    midpoint = [(p_i + q_i) / 2 for p_i, q_i in zip(p, q)]
    return 0.5 * sum(p_i * math.log(p_i / m_i) for p_i, m_i in zip(p, midpoint)) + 0.5 * sum(q_i * math.log(q_i / m_i) for q_i, m_i in zip(q, midpoint))


def ks_statistic(expected: list[int], actual: list[int]) -> float:
    p = _probabilities(expected)
    q = _probabilities(actual)
    p_cdf = q_cdf = 0.0
    max_delta = 0.0
    for p_i, q_i in zip(p, q):
        p_cdf += p_i
        q_cdf += q_i
        max_delta = max(max_delta, abs(p_cdf - q_cdf))
    return max_delta

