"""Tests for the reusable data ingestion module."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.data_ingestion import (
    CSVDataSource,
    DataIngestionConfig,
    DataSourceConfig,
    DataIngestionPipeline,
)


FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_data_source_validation_missing_file(tmp_path: Path) -> None:
    config = DataSourceConfig(type="csv", path=tmp_path / "missing.csv")
    with pytest.raises(FileNotFoundError):
        config.validate()


def test_csv_data_source_loads_fixture(tmp_path: Path) -> None:
    source_path = FIXTURES_DIR / "solar_sample.csv"
    config = DataSourceConfig(type="csv", path=source_path)
    data_source = CSVDataSource(config=config)

    frame = data_source.load()

    assert not frame.empty
    assert frame.shape == (3, 3)
    assert set(frame.columns) == {"site", "country", "ghi"}


def test_pipeline_writes_ingested_file(tmp_path: Path) -> None:
    source_path = FIXTURES_DIR / "solar_sample.csv"
    output_dir = tmp_path / "output"

    config = DataIngestionConfig(
        source=DataSourceConfig(type="csv", path=source_path),
        output_dir=output_dir,
        output_filename="solar_sample_ingested.csv",
        overwrite=False,
    )

    pipeline = DataIngestionPipeline(config=config)
    output_path = pipeline.run()

    assert output_path.exists()
    ingested = pd.read_csv(output_path)
    original = pd.read_csv(source_path)

    pd.testing.assert_frame_equal(ingested, original)

