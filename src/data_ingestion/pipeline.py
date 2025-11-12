"""Core orchestration logic for data ingestion workflows."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable

import pandas as pd

from .config import DataIngestionConfig, DataSourceConfig
from .sources import DataSource, build_data_source

LOGGER = logging.getLogger(__name__)


class DataIngestionPipeline:
    """Pipeline that reads raw data and persists a cleaned artefact.

    Parameters
    ----------
    config:
        Validated ingestion configuration containing source and destination
        metadata.
    source_builder:
        Optional callable that returns a :class:`DataSource` when provided with
        the source configuration. This allows dependency injection during
        testing.
    """

    def __init__(
        self,
        config: DataIngestionConfig,
        *,
        source_builder: Callable[[DataSourceConfig], DataSource] | None = None,
    ) -> None:
        self.config = config
        self._build_source: Callable[[DataSourceConfig], DataSource] = (
            source_builder or build_data_source
        )

    def run(self) -> Path:
        """Execute the ingestion pipeline and return the written file path."""
        LOGGER.debug("Validating data ingestion configuration.")
        self.config.validate()

        output_dir = self.config.output_dir
        if not output_dir.exists():
            if self.config.create_output_dir:
                LOGGER.info("Creating output directory at %s", output_dir)
                output_dir.mkdir(parents=True, exist_ok=True)
            else:
                raise FileNotFoundError(
                    f"Output directory '{output_dir}' does not exist."
                )

        output_file = self._derive_output_path()
        if output_file.exists() and not self.config.overwrite:
            raise FileExistsError(
                f"Output file '{output_file}' already exists. "
                "Enable overwrite to replace it."
            )

        source = self._build_source(self.config.source)
        data_frame = self._load_data(source)
        self._write_output(data_frame, output_file)

        LOGGER.info("Ingestion pipeline completed successfully: %s", output_file)
        return output_file

    def _derive_output_path(self) -> Path:
        filename = (
            self.config.output_filename
            if self.config.output_filename is not None
            else f"{self.config.source.path.stem}_ingested.csv"
        )
        return self.config.output_dir / filename

    def _load_data(self, source: DataSource) -> pd.DataFrame:
        LOGGER.debug("Loading data using %s", source.__class__.__name__)
        data_frame = source.load()
        if data_frame.empty:
            LOGGER.warning("Loaded data frame is empty.")
        return data_frame

    def _write_output(self, data_frame: pd.DataFrame, output_file: Path) -> None:
        LOGGER.debug(
            "Writing data frame with %d rows to %s", len(data_frame.index), output_file
        )
        data_frame.to_csv(output_file, index=False)

