## Scripts

This directory contains executable entry points that wrap project modules.

### `ingest_data.py`

Runs the reusable data ingestion pipeline defined in `src/data_ingestion`.

```bash
python -m src.scripts.ingest_data \
  --source-path data/raw/sample.csv \
  --output-dir data/processed \
  --output-filename sample_ingested.csv
```

**Key flags**
- `--config`: JSON file describing a `DataIngestionConfig`.
- `--read-param KEY=VALUE`: additional `pandas.read_csv` keyword arguments.
- `--overwrite`: overwrite the output file if it already exists.
- `--verbose`: enable debug logging for troubleshooting.

Refer to `src/scripts/ingest_data.py` for the full argument list.

