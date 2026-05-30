from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from monitoring_system.connectors.base import DataConnector
from monitoring_system.core.models import Dataset, PipelineMetadata
from monitoring_system.utils.types import infer_type


class CsvConnector(DataConnector):
    def read_dataset(self, dataset_name: str, uri: str) -> Dataset:
        with Path(uri).open("r", newline="", encoding="utf-8") as file:
            rows: list[dict[str, Any]] = list(csv.DictReader(file))
        return Dataset(name=dataset_name, rows=rows, source_uri=uri)

    def discover_metadata(self, dataset: Dataset, pipeline: str) -> PipelineMetadata:
        columns = {}
        for column in dataset.columns:
            values = [row.get(column) for row in dataset.rows]
            columns[column] = infer_type(values)
        return PipelineMetadata(
            pipeline=pipeline,
            dataset=dataset.name,
            source_uri=dataset.source_uri,
            columns=columns,
            row_count=len(dataset.rows),
        )

