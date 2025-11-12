"""Command-line entry point for the data ingestion pipeline.

Usage examples
--------------
Run with explicit arguments::

    python -m src.scripts.ingest_data \\
        --source-path data/raw/sample.csv \\
        --output-dir data/processed \\
        --output-filename sample_clean.csv

Run using a JSON configuration file::

    python -m src.scripts.ingest_data --config configs/ingest_sample.json
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
from typing import Any

from ..data_ingestion import DataIngestionConfig, DataSourceConfig, DataIngestionPipeline

LOGGER = logging.getLogger(__name__)


def parse_cli_arguments(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Run the KAIM Week 0 data ingestion pipeline."
    )
    parser.add_argument(
        "--config",
        type=Path,
        help="Optional path to a JSON configuration file describing the job.",
    )
    parser.add_argument(
        "--source-path",
        type=Path,
        help="Path to the raw CSV source file (required if --config is omitted).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory where the ingested dataset will be written.",
    )
    parser.add_argument(
        "--output-filename",
        help="Optional file name for the ingested dataset (defaults to <source>_ingested.csv).",
    )
    parser.add_argument(
        "--encoding",
        default="utf-8",
        help="Encoding used to read the CSV source (default: utf-8).",
    )
    parser.add_argument(
        "--read-param",
        dest="read_params",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Additional read_csv keyword arguments (repeatable).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the output file if it already exists.",
    )
    parser.add_argument(
        "--no-create-dir",
        action="store_true",
        help="Disable automatic creation of the output directory.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging.",
    )
    return parser.parse_args(argv)


def _load_json_config(path: Path) -> dict[str, Any]:
    try:
        raw_content = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Configuration file '{path}' could not be found."
        ) from exc

    try:
        return json.loads(raw_content)
    except json.JSONDecodeError as exc:  # pragma: no cover - defensive rethrow
        snippet = raw_content[:100]
        raise ValueError(
            f"Configuration file '{path}' is not valid JSON: {exc.msg}. "
            f"Offending content starts with: {snippet!r}"
        ) from exc


def _parse_read_params(pairs: list[str]) -> dict[str, Any]:
    params: dict[str, Any] = {}
    for pair in pairs:
        if "=" not in pair:
            raise ValueError(
                f"Invalid --read-param value '{pair}'. Expected format KEY=VALUE."
            )
        key, value = pair.split("=", maxsplit=1)
        params[key] = value
    return params


def _build_config_from_args(args: argparse.Namespace) -> DataIngestionConfig:
    if args.config:
        config_mapping = _load_json_config(args.config)
        return DataIngestionConfig.from_dict(config_mapping)

    missing_arguments = [
        flag
        for flag, value in [
            ("--source-path", args.source_path),
            ("--output-dir", args.output_dir),
        ]
        if value is None
    ]
    if missing_arguments:
        flags = ", ".join(missing_arguments)
        raise ValueError(
            f"Missing required CLI arguments: {flags}. "
            "Either provide them explicitly or use --config."
        )

    read_params = _parse_read_params(args.read_params)

    source_config = DataSourceConfig(
        type="csv",
        path=args.source_path,
        encoding=args.encoding,
        read_params=read_params,
    )

    return DataIngestionConfig(
        source=source_config,
        output_dir=args.output_dir,
        output_filename=args.output_filename,
        create_output_dir=not args.no_create_dir,
        overwrite=args.overwrite,
    )


def main(argv: list[str] | None = None) -> Path:
    args = parse_cli_arguments(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    LOGGER.info("Starting data ingestion job.")
    config = _build_config_from_args(args)
    pipeline = DataIngestionPipeline(config=config)
    output_path = pipeline.run()
    LOGGER.info("Data ingestion completed. Output written to %s", output_path)
    return output_path


if __name__ == "__main__":  # pragma: no cover - manual execution
    main()

