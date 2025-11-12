"""Typed configuration models for data ingestion workflows."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Mapping, MutableMapping


DataSourceType = Literal["csv"]


@dataclass(slots=True)
class DataSourceConfig:
    """Configuration describing how to access a raw data source.

    Parameters
    ----------
    type:
        The type of data source. Only ``\"csv\"`` is currently supported, but
        the enum is kept extensible so new sources can be added without
        breaking the API.
    path:
        Filesystem path to the raw data. May be absolute or relative to the
        project root.
    encoding:
        Optional file encoding to use when reading text data. Defaults to
        UTF-8.
    read_params:
        Additional keyword arguments that will be forwarded to the specific
        reader implementation (for example ``pandas.read_csv``).
    """

    type: DataSourceType
    path: Path
    encoding: str = "utf-8"
    read_params: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        """Validate that the source path exists and is readable."""
        if not self.path.exists():
            raise FileNotFoundError(
                f"Source file '{self.path}' was not found. "
                "Update the configuration or place the file on disk."
            )
        if not self.path.is_file():
            raise ValueError(
                f"Source path '{self.path}' must point to a regular file."
            )

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "DataSourceConfig":
        """Create a configuration instance from a serialisable mapping."""
        payload_copy: MutableMapping[str, Any] = dict(payload)
        try:
            type_value = payload_copy.pop("type")
            path_value = Path(payload_copy.pop("path"))
        except KeyError as exc:
            missing = exc.args[0]
            raise KeyError(
                f"Missing required data source configuration field '{missing}'."
            ) from exc

        encoding = payload_copy.pop("encoding", "utf-8")
        read_params = payload_copy.pop("read_params", {})

        if payload_copy:
            unexpected = ", ".join(sorted(payload_copy))
            raise ValueError(
                f"Unexpected data source configuration fields: {unexpected}"
            )

        return cls(
            type=type_value,
            path=path_value,
            encoding=encoding,
            read_params=dict(read_params),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialise the configuration to a plain dictionary."""
        return {
            "type": self.type,
            "path": str(self.path),
            "encoding": self.encoding,
            "read_params": dict(self.read_params),
        }


@dataclass(slots=True)
class DataIngestionConfig:
    """Orchestrator-level configuration describing an ingestion job.

    Parameters
    ----------
    source:
        A validated :class:`DataSourceConfig` describing the raw input
        location.
    output_dir:
        Destination directory where outputs will be written. The directory will
        be created if it does not exist and ``create_output_dir`` is ``True``.
    output_format:
        String describing the desired output format. Currently only ``\"csv\"``
        is supported. The field is future-proofed to support additional formats
        such as Parquet.
    output_filename:
        Optional file name (without directories) to use for the ingested data.
        If omitted, the pipeline will derive one from the source path.
    create_output_dir:
        Whether to create the output directory if it does not exist.
    overwrite:
        Whether to overwrite an existing output file. If ``False`` and the
        target file exists, the pipeline will raise a :class:`FileExistsError`.
    """

    source: DataSourceConfig
    output_dir: Path
    output_format: Literal["csv"] = "csv"
    output_filename: str | None = None
    create_output_dir: bool = True
    overwrite: bool = False

    def validate(self) -> None:
        """Validate the ingestion configuration."""
        self.source.validate()

        if self.output_format != "csv":
            raise ValueError(
                f"Unsupported output format '{self.output_format}'. "
                "Only 'csv' is currently supported."
            )

        if not self.output_dir.exists() and not self.create_output_dir:
            raise FileNotFoundError(
                f"Output directory '{self.output_dir}' does not exist and "
                "automatic creation is disabled."
            )

        if self.output_filename is not None and "/" in self.output_filename:
            raise ValueError(
                "The output filename must not contain directory separators."
            )

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "DataIngestionConfig":
        """Create a configuration instance from a serialisable mapping."""
        payload_copy: MutableMapping[str, Any] = dict(payload)

        source_payload = payload_copy.pop("source", None)
        if source_payload is None:
            raise KeyError("Missing required field 'source' in configuration.")

        output_dir_value = Path(payload_copy.pop("output_dir"))
        output_format_value = payload_copy.pop("output_format", "csv")
        output_filename_value = payload_copy.pop("output_filename", None)
        create_output_dir_value = payload_copy.pop("create_output_dir", True)
        overwrite_value = payload_copy.pop("overwrite", False)

        if payload_copy:
            unexpected = ", ".join(sorted(payload_copy))
            raise ValueError(
                f"Unexpected ingestion configuration fields: {unexpected}"
            )

        return cls(
            source=DataSourceConfig.from_dict(source_payload),
            output_dir=output_dir_value,
            output_format=output_format_value,
            output_filename=output_filename_value,
            create_output_dir=create_output_dir_value,
            overwrite=overwrite_value,
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialise the configuration to a plain dictionary."""
        return {
            "source": self.source.to_dict(),
            "output_dir": str(self.output_dir),
            "output_format": self.output_format,
            "output_filename": self.output_filename,
            "create_output_dir": self.create_output_dir,
            "overwrite": self.overwrite,
        }

