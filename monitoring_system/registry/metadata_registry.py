from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from monitoring_system.core.models import MonitoringRun, PipelineMetadata


class MetadataRegistry:
    def upsert_metadata(self, metadata: PipelineMetadata) -> None:
        raise NotImplementedError

    def latest_metadata(self, dataset: str) -> dict | None:
        raise NotImplementedError

    def save_run(self, run: MonitoringRun) -> None:
        raise NotImplementedError

    def latest_run(self) -> dict | None:
        raise NotImplementedError


class LocalMetadataRegistry(MetadataRegistry):
    def __init__(self, root: str = ".monitoring_registry") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def upsert_metadata(self, metadata: PipelineMetadata) -> None:
        self._write(f"metadata_{metadata.dataset}.json", asdict(metadata))

    def latest_metadata(self, dataset: str) -> dict | None:
        return self._read(f"metadata_{dataset}.json")

    def save_run(self, run: MonitoringRun) -> None:
        payload = asdict(run)
        self._write(f"run_{run.run_id}.json", payload)
        self._write("latest_run.json", payload)

    def latest_run(self) -> dict | None:
        return self._read("latest_run.json")

    def _write(self, name: str, payload: dict) -> None:
        (self.root / name).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _read(self, name: str) -> dict | None:
        path = self.root / name
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

