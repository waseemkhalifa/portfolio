# Telecom Data Platform

A local data engineering project that generates synthetic telecom events, streams them through Kafka, lands and cleans the data with Apache Spark, and transforms the silver datasets into customer analytics models with dbt and DuckDB.

The project covers three event domains:

- **Customer events:** signups, package upgrades and downgrades, add-on purchases, contract renewals, support contacts, and churn
- **Billing events:** invoices, payments, failed payments, direct debit cancellations, refunds, and late payments
- **Network events:** calls, dropped calls, data sessions, SMS, outages, roaming, and speed tests

## Architecture

```text
Python producers
      |
      v
Kafka topics
  |- customer-events
  |- billing-events
  |- network-events
      |
      +--> Kafka consumer scripts --> data/*.jsonl
      |
      v
Spark bronze Structured Streaming jobs
      |
      v
data/bronze/<event_name>/  +  checkpoints/<event_name>/
      |
      v
Spark silver batch jobs
      |
      v
data/silver/<event_name>/*.parquet
      |
      v
dbt external sources (DuckDB)
      |
      v
Staging -> intermediate models -> customer marts
```

The producer scripts create realistic JSON events and publish them to Kafka every few seconds. Optional Kafka consumer scripts append the same raw payloads to JSONL files for replay and debugging.

The Spark bronze jobs use Kafka Structured Streaming, explicit PySpark schemas, append output mode, and checkpoint locations for recovery. The silver jobs read the bronze Parquet data, filter null `event_id` and `customer_id` values, normalize `event_type` to lowercase, add `processed_timestamp`, and overwrite Parquet datasets in the silver area.

dbt reads the silver Parquet files through a DuckDB external-source configuration. It provides staging, intermediate, and mart models focused on customer add-on and package activity. The project also includes a CI-only DuckDB environment with deterministic fixture data.

## Project structure

```text
.
├── README.md
├── docker-compose.yml
├── requirements.txt
├── requirements-ci.txt
├── set_env.sh
├── ci.duckdb
├── ci/
│   ├── profiles.yml
│   └── .user.yml
├── scripts/
│   └── create_ci_environment.py
├── producer/
│   ├── customer_events.py
│   ├── billing_events.py
│   └── network_events.py
├── consumer/
│   ├── event_consumer.py
│   ├── customer_events_consumer.py
│   ├── billing_events_consumer.py
│   └── network_events_consumer.py
├── spark/
│   ├── bronze/
│   │   ├── bronze_customer_events.py
│   │   ├── bronze_billing_events.py
│   │   └── bronze_network_events.py
│   └── silver/
│       ├── silver_event_processor.py
│       ├── silver_customer_events.py
│       ├── silver_billing_events.py
│       └── silver_network_events.py
├── dbt/telecom_data_platform/
│   ├── dbt_project.yml
│   └── models/
│       ├── staging/
│       ├── intermediate/customer/
│       └── marts/customer/
├── checkpoints/
├── data/
│   ├── customer_events.jsonl
│   ├── billing_events.jsonl
│   ├── network_events.jsonl
│   ├── bronze/
│   ├── silver/
│   └── ci/silver/
└── .github/workflows/
    └── ci__telecoms_data_platform.yml
```

## Technology stack

- Python
- Apache Kafka
- Apache Spark 3.5 / PySpark
- Parquet
- dbt Core
- dbt-duckdb
- DuckDB
- Faker
- Docker Compose
- GitHub Actions

## Prerequisites

- Docker with Docker Compose
- Python 3.9+ (Python 3.12 is used in CI)
- `pip`

Create a virtual environment and install dependencies:

```bash
cd telecom-data-platform
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Start infrastructure

From the project root:

```bash
docker compose up -d
docker compose ps
```

Docker Compose starts:

- Kafka at `localhost:9092`
- Spark Master UI at `http://localhost:8080`
- Spark Worker UI at `http://localhost:8081`

To stop the infrastructure:

```bash
docker compose down
```

## Generate events

Run each producer in a separate terminal:

```bash
python producer/customer_events.py
python producer/billing_events.py
python producer/network_events.py
```

The producer loop emits an event every two seconds until interrupted with `Ctrl+C`.

## Capture raw Kafka messages

The optional consumer scripts continuously append JSON messages to the JSONL files in `data/`:

```bash
python consumer/customer_events_consumer.py
python consumer/billing_events_consumer.py
python consumer/network_events_consumer.py
```

Output:

```text
data/customer_events.jsonl
data/billing_events.jsonl
data/network_events.jsonl
```

## Run the bronze layer

Start one bronze streaming job per domain in separate terminals:

```bash
python spark/bronze/bronze_customer_events.py
python spark/bronze/bronze_billing_events.py
python spark/bronze/bronze_network_events.py
```

The jobs append parsed Kafka payloads to:

```text
data/bronze/customer_events
data/bronze/billing_events
data/bronze/network_events
```

Checkpoint state is stored under the matching `checkpoints/<event_name>` directories. These checkpoints should remain intact across restarts when using the same input topic and data location.

## Run the silver layer

Run the batch processing entrypoints after bronze data is available:

```bash
python spark/silver/silver_customer_events.py
python spark/silver/silver_billing_events.py
python spark/silver/silver_network_events.py
```

Silver output is written to:

```text
data/silver/customer_events
data/silver/billing_events
data/silver/network_events
```

The shared processor in `spark/silver/silver_event_processor.py` is reusable:

```python
from silver_event_processor import process_silver_events

process_silver_events("customer_events")
```

The processor accepts a custom tuple of required columns:

```python
process_silver_events(
    "customer_events",
    required_columns=("event_id", "customer_id"),
)
```

## Run dbt models

Set the project-local silver path:

```bash
source set_env.sh
```

Then run dbt with the included DuckDB profile:

```bash
export DBT_PROFILES_DIR="$PWD/ci"

cd dbt/telecom_data_platform
dbt debug --target ci
dbt build --target ci
dbt docs generate --target ci
```

The dbt project sources:

- `silver.customer_events`
- `silver.billing_events`
- `silver.network_events`

The source location is supplied by `SILVER_DATA_PATH` and resolves Parquet files below `data/silver`.

The customer data flow currently builds:

1. `stg_customer` for typed customer event records
2. Incremental add-on and package activity models
3. Aggregated customer-date activity models
4. `mart_customer` with activity flags and details
5. Customer add-on and package mart views

## CI and local fixture build

GitHub Actions performs:

- Python syntax compilation
- Ruff checks for `producer`, `spark`, and `scripts`
- Deterministic silver fixture creation
- dbt configuration validation
- dbt parsing
- Full-refresh and regular dbt builds
- dbt documentation generation

The fixture script creates 3 customer events, 6 billing events, and 7 network events in `data/ci/silver/` and opens them as DuckDB views in `ci.duckdb`.

Run the same fixture setup locally:

```bash
export CI_DUCKDB_PATH="$PWD/ci.duckdb"
export SILVER_DATA_PATH="$PWD/data/ci/silver"
python scripts/create_ci_environment.py

export DBT_PROFILES_DIR="$PWD/ci"
cd dbt/telecom_data_platform
dbt build --target ci --full-refresh
```

## Typical local run

```bash
# 1. Start Kafka and Spark
docker compose up -d

# 2. Activate the environment
source .venv/bin/activate
source set_env.sh

# 3. Start all three producers
python producer/customer_events.py &
python producer/billing_events.py &
python producer/network_events.py &

# 4. Start bronze ingestion
python spark/bronze/bronze_customer_events.py &
python spark/bronze/bronze_billing_events.py &
python spark/bronze/bronze_network_events.py &

# 5. Wait for bronze files to arrive, then process silver
python spark/silver/silver_customer_events.py
python spark/silver/silver_billing_events.py
python spark/silver/silver_network_events.py

# 6. Build dbt models
export DBT_PROFILES_DIR="$PWD/ci"
cd dbt/telecom_data_platform
dbt build --target ci
```

## Reset generated state

To return the streaming and transformation directories to a clean state, stop all running producer and Spark processes before removing these project directories:

```bash
rm -rf data/bronze data/silver checkpoints/customer_events \
  checkpoints/billing_events checkpoints/network_events
```

`ci.duckdb` and `data/ci/silver/` are rebuildable by running `scripts/create_ci_environment.py`. The JSONL consumer output files are retained in `data/` unless removed explicitly.
