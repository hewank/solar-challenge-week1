"""Utilities for building reusable data ingestion workflows.

This package provides the following public interfaces:

* `DataIngestionConfig` – validated configuration describing both the source
  dataset and the desired output location.
* `DataSource` / `CSVDataSource` – pluggable data source abstractions that know
  how to load raw data into memory.
* `DataIngestionPipeline` – an orchestrator that wires together configuration,
  data sources, and persistence so ingestion jobs can run programmatically or
  via a CLI.
"""

from .config import DataIngestionConfig, DataSourceConfig
from .pipeline import DataIngestionPipeline
from .sources import CSVDataSource, DataSource

__all__ = [
    "DataIngestionConfig",
    "DataSourceConfig",
    "DataSource",
    "CSVDataSource",
    "DataIngestionPipeline",
]
