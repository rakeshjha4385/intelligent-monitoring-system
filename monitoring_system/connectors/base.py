from __future__ import annotations

from abc import ABC, abstractmethod

from monitoring_system.core.models import Dataset, PipelineMetadata


class DataConnector(ABC):
    """Cloud/platform-neutral connector interface."""

    @abstractmethod
    def read_dataset(self, dataset_name: str, uri: str) -> Dataset:
        raise NotImplementedError

    @abstractmethod
    def discover_metadata(self, dataset: Dataset, pipeline: str) -> PipelineMetadata:
        raise NotImplementedError

