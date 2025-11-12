# Solar Data Discovery

## Overview
Cross-country solar farm analysis for MoonLight Energy Solutions, analyzing environmental measurement data from Benin, Sierra Leone, and Togo to identify high-potential regions for solar installation.

## Business Objective
Perform quick analysis of environmental measurements and translate observations into a strategy report focusing on identifying key trends and valuable insights that support data-driven recommendations for solar investments aligned with long-term sustainability goals.

## Dataset
The data includes measurements for:
- Solar radiation (GHI, DNI, DHI)
- Temperature and humidity
- Wind conditions
- Sensor readings (ModA, ModB)
- Cleaning events

## Setup

### Environment
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Data Ingestion Workflow

The repository includes a reusable ingestion pipeline under `src/data_ingestion`
that standardises how raw CSV exports are prepared for analysis.

- Configurations are captured with `DataIngestionConfig` and validated before
  execution.
- Data sources are abstracted via `CSVDataSource`, making it easy to plug in new
  source types later.
- `DataIngestionPipeline` orchestrates ingestion jobs so they can be scripted or
  run via the command-line interface.

### Quickstart

Run the ingestion pipeline directly from the command line:

```bash
python -m src.scripts.ingest_data \
  --source-path data/raw/benin.csv \
  --output-dir data/processed \
  --output-filename benin_ingested.csv
```

For more complex jobs, describe the configuration in JSON and pass it via
`--config`. See `src/scripts/README.md` for detailed CLI usage.

## Current Progress

- ✅ Repository scaffolding with notebooks, scripts, and CI workflow.
- ✅ Implemented data ingestion module with CLI entry point.
- 🧪 Next: expand profiling and EDA notebooks powered by ingested datasets.

