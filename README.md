# NYC Taxi Batch Data Engineering Pipeline

## Project Overview

This project implements a batch data engineering pipeline using the NYC Yellow Taxi January 2024 dataset.

The pipeline ingests raw taxi trip data, stores it in MinIO, processes and aggregates it using Apache Spark, and loads the resulting feature data into PostgreSQL.

## Technologies Used

- Python
- Apache Spark (PySpark)
- MinIO
- PostgreSQL
- Docker and Docker Compose
- Pytest

## Dataset

**Source:** NYC Taxi and Limousine Commission (TLC)

**Dataset:** Yellow Taxi Trip Records – January 2024

**Format:** Parquet

**Original records:** 2,964,624

## Pipeline Architecture

1. **Data ingestion:** The raw Parquet dataset is inspected and uploaded to MinIO.
2. **Data processing:** Apache Spark filters invalid records and processes January 2024 taxi trips.
3. **Feature aggregation:** Trip data is aggregated by pickup location.
4. **Database loading:** Aggregated features are loaded into PostgreSQL.
5. **Testing:** Pytest checks service connections and data quality.

## Processing Results

- Original records: 2,964,624
- Clean records: 2,869,641
- Aggregated feature records: 257

## Project Structure

```text
nyc-taxi-batch-pipeline/
├── database/
│   ├── create_features_table.sql
│   └── load_features.py
├── ingestion/
│   ├── inspect_dataset.py
│   └── upload_to_minio.py
├── spark/
│   └── process_taxi_data.py
├── tests/
│   ├── test_connections.py
│   └── test_data_quality.py
├── Dockerfile.loader
├── Dockerfile.spark
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Running the Pipeline

Start the services and run the processing pipeline with:

```bash
docker compose --profile processing up --build --abort-on-container-exit
```

This runs the Spark processing and PostgreSQL loading stages using Docker Compose.

## Running Tests

Start the supporting services:

```bash
docker compose up -d
```

Activate the Python virtual environment and run:

```bash
.venv\Scripts\activate
python -m pytest tests -v
```

## Results

The pipeline successfully processed the January 2024 dataset, producing 257 aggregated feature records in PostgreSQL. All 7 automated tests passed during validation.

## Repository

GitHub: https://github.com/Jayatheertha-01/nyc-taxi-batch-pipeline

## Dataset Setup

The raw dataset is not included in this GitHub repository because of its file size.

1. Download the January 2024 Yellow Taxi Trip Records from the [NYC Taxi and Limousine Commission](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
2. Create the following folder structure in the project root:

   ```text
   data/
   └── raw/
   ```

3. Place the downloaded Parquet file inside `data/raw/` using this exact filename:

   `yellow_tripdata_2024-01.parquet`

4. Create a `.env` file in the project root and configure the required MinIO and PostgreSQL credentials. Use the variable names shown in the project's configuration and never commit this file to GitHub.