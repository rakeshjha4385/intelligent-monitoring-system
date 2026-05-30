from __future__ import annotations

from statistics import median

from monitoring_system.core.models import Dataset, Finding
from monitoring_system.utils.types import to_float


class AnomalyDetector:
    """Uses sklearn IsolationForest when available; otherwise robust MAD scoring."""

    def detect(self, dataset: Dataset, numeric_columns: list[str] | None = None) -> list[Finding]:
        numeric_columns = numeric_columns or self._numeric_columns(dataset)
        if not numeric_columns:
            return []
        matrix = []
        for row in dataset.rows:
            values = [to_float(row.get(column)) for column in numeric_columns]
            if all(value is not None for value in values):
                matrix.append([float(value) for value in values if value is not None])
        if len(matrix) < 5:
            return []
        try:
            return self._isolation_forest(matrix, numeric_columns)
        except Exception:
            return self._robust_mad(matrix, numeric_columns)

    def _numeric_columns(self, dataset: Dataset) -> list[str]:
        result = []
        for column in dataset.columns:
            values = [to_float(row.get(column)) for row in dataset.rows]
            if sum(value is not None for value in values) >= max(3, len(values) // 2):
                result.append(column)
        return result

    def _isolation_forest(self, matrix: list[list[float]], columns: list[str]) -> list[Finding]:
        from sklearn.ensemble import IsolationForest  # type: ignore

        model = IsolationForest(contamination="auto", random_state=42)
        predictions = model.fit_predict(matrix)
        anomalies = [index for index, prediction in enumerate(predictions) if prediction == -1]
        if not anomalies:
            return []
        return [Finding(
            "anomaly.isolation_forest",
            "warning",
            "Isolation Forest detected anomalous rows.",
            {"columns": columns, "anomaly_rows": anomalies[:20], "count": len(anomalies)},
        )]

    def _robust_mad(self, matrix: list[list[float]], columns: list[str]) -> list[Finding]:
        transposed = list(zip(*matrix))
        centers = [median(values) for values in transposed]
        mads = [median([abs(value - center) for value in values]) or 1.0 for values, center in zip(transposed, centers)]
        anomalies = []
        for index, row in enumerate(matrix):
            score = max(abs(value - centers[pos]) / mads[pos] for pos, value in enumerate(row))
            if score > 6.0:
                anomalies.append({"row": index, "score": score})
        if not anomalies:
            return []
        return [Finding(
            "anomaly.robust_mad",
            "warning",
            "Robust fallback detector found anomalous rows.",
            {"columns": columns, "anomalies": anomalies[:20], "count": len(anomalies)},
        )]

