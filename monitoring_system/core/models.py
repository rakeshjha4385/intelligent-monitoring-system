from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass(frozen=True)
class ColumnContract:
    name: str
    type: str
    required: bool = False
    nullable: bool = True
    unique: bool = False
    min: float | None = None
    max: float | None = None
    pattern: str | None = None


@dataclass(frozen=True)
class DataContract:
    contract_id: str
    dataset: str
    pipeline: str
    owner: str
    version: str
    source: dict[str, Any]
    schema: list[ColumnContract]
    quality_rules: dict[str, Any]
    freshness: dict[str, Any]
    drift_rules: dict[str, Any]
    alerting: dict[str, Any]


@dataclass(frozen=True)
class Dataset:
    name: str
    rows: list[dict[str, Any]]
    source_uri: str = ""

    @property
    def columns(self) -> list[str]:
        if not self.rows:
            return []
        seen: list[str] = []
        for row in self.rows:
            for key in row:
                if key not in seen:
                    seen.append(key)
        return seen


@dataclass(frozen=True)
class PipelineMetadata:
    pipeline: str
    dataset: str
    source_uri: str
    columns: dict[str, str]
    row_count: int
    observed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class Finding:
    check: str
    severity: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass
class MonitoringRun:
    run_id: str
    contract_id: str
    dataset: str
    pipeline: str
    status: str
    findings: list[Finding]
    metrics: dict[str, Any]
    started_at: str
    finished_at: str

