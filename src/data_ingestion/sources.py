"""Data source abstractions used by the ingestion pipeline."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import pandas as pd

from .config import DataSourceConfig

LOGGER = logging.getLogger(__name__)


class DataSource(ABC):
    """Abstract base class for concrete data sources."""

    def __init__(self, config: DataSourceConfig) -> None:
        self.config = config

    @abstractmethod
    def load(self) -> pd.DataFrame:
        """Load data from the underlying source and return a DataFrame."""


class CSVDataSource(DataSource):
    """Read delimited text files using :func:`pandas.read_csv`.

    The implementation delegates to pandas but adds validated logging so users
    can understand what is being read and with which parameters.
    """

    def load(self) -> pd.DataFrame:
        self.config.validate()

        source_path: Path = self.config.path
        read_params: dict[str, Any] = {"encoding": self.config.encoding}
        read_params.update(self.config.read_params)

        LOGGER.info(
            "Loading CSV source from %s with params=%s",
            source_path,
            read_params,
        )

        try:
            return pd.read_csv(source_path, **read_params)
        except Exception as exc:  # pragma: no cover - re-raise with context
            raise RuntimeError(
                f"Failed to read CSV data from '{source_path}'."
            ) from exc


def build_data_source(config: DataSourceConfig) -> DataSource:
    """Factory that returns an appropriate :class:`DataSource` implementation."""
    if config.type == "csv":
        return CSVDataSource(config=config)

    raise ValueError(
        f"Unsupported data source type '{config.type}'. "
        "Add a concrete implementation in `sources.py`."
    )

