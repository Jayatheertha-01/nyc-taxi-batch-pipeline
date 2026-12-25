# NYC Taxi Batch Data Engineering Pipeline

## 1. Project Overview

This project implements a batch data engineering pipeline using the NYC Yellow Taxi January 2024 dataset published by the New York City Taxi and Limousine Commission (TLC).

The pipeline uploads the original Parquet dataset to MinIO, processes and aggregates the taxi trip data using Apache Spark, and loads the resulting feature records into PostgreSQL.

The project demonstrates data ingestion, object storage, data processing, data integrity verification, database loading, Docker orchestration, and automated testing.

## 2. Technologies Used

- Python
- Apache Spark (PySpark)
- MinIO
- PostgreSQL 16
- Docker and Docker Compose
- Pytest
- Boto3
- Pandas
- PyArrow
- Psycopg2

## 3. Dataset

**Source:** NYC Taxi and Limousine Commission (TLC)

**Dataset:** Yellow Taxi Trip Records – January 2024

**Format:** Parquet

**Original records:** 2,964,624

The raw dataset is not included in this repository because of its file size.

Download the January 2024 Yellow Taxi Trip Records from the official [NYC TLC Trip Record Data website](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).

Save the file using this exact filename:

`yellow_tripdata_2024-01.parquet`

## 4. Pipeline Architecture

The pipeline consists of the following stages:

1. **Data ingestion:** The raw Parquet dataset is inspected and uploaded to MinIO.
2. **Data integrity verification:** SHA-256 checksums are calculated for the local dataset and the object downloaded from MinIO. The checksums are compared to verify file integrity.
3. **Data processing:** Apache Spark reads the raw dataset and filters invalid records.
4. **Feature aggregation:** Clean records are grouped by year, month, and pickup location.
5. **Database loading:** The aggregated feature records are loaded into PostgreSQL.
6. **Automated testing:** Pytest checks service connections and data quality.

The MinIO upload is performed as a separate ingestion step. The Docker Compose processing profile runs the Spark processing and PostgreSQL loading stages.

## 5. Project Structure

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

The `data/raw/` and `data/processed/` directories are created locally and are used for the raw dataset and processed output.

## 6. Prerequisites

Before running the project, install the following:

- Windows 11 or another supported operating system
- Python
- Docker Desktop with Docker Compose
- Git (for cloning the repository)

Docker Desktop must be running before starting the containerized services.

## 7. Installation and Configuration

### 7.1 Clone the repository

Open Windows Command Prompt (CMD) and run:

```cmd
git clone https://github.com/Jayatheertha-01/nyc-taxi-batch-pipeline.git
cd nyc-taxi-batch-pipeline
```

### 7.2 Create a Python virtual environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### 7.3 Install Python dependencies

```cmd
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The dependencies are listed in `requirements.txt`.

### 7.4 Configure environment variables

Create a file named `.env` in the project root.

Add the following variables:

```text
MINIO_ROOT_USER=your_minio_username
MINIO_ROOT_PASSWORD=your_minio_password
POSTGRES_PASSWORD=your_postgres_password
MINIO_ENDPOINT=http://localhost:9000
```

Replace the example values with your own credentials.

The Docker Compose configuration uses the following PostgreSQL settings:

- Database: `nyc_taxi`
- Username: `taxi_user`
- Port: `5432`

The `.env` file contains sensitive credentials and must not be committed to the public GitHub repository.

### 7.5 Prepare the dataset

Download the January 2024 Yellow Taxi Parquet dataset from the official TLC website.

Create the following directory structure in the project root:

```text
data/
├── raw/
└── processed/
```

Place the downloaded file inside `data/raw/`:

```text
data/raw/yellow_tripdata_2024-01.parquet
```

Ensure that the filename matches exactly.

## 8. Running the Pipeline

### 8.1 Start MinIO and PostgreSQL

Ensure Docker Desktop is running.

Start the supporting services:

```cmd
docker compose up -d
```

This starts MinIO and PostgreSQL.

MinIO can be accessed through:

- API endpoint: `http://localhost:9000`
- Web console: `http://localhost:9001`

Use the MinIO credentials configured in the `.env` file.

### 8.2 Inspect the dataset

Activate the Python virtual environment if it is not already active:

```cmd
.venv\Scripts\activate
```

Run the dataset inspection script:

```cmd
python ingestion/inspect_dataset.py
```

### 8.3 Upload the dataset to MinIO

Run:

```cmd
python ingestion/upload_to_minio.py
```

The upload script uses the following MinIO configuration:

- Bucket: `nyc-taxi-raw`
- Object path: `2024/01/yellow_tripdata_2024-01.parquet`

The script calculates the local SHA-256 checksum, uploads the Parquet file, checks the uploaded object, downloads it for verification, and compares the checksums.

A successful integrity verification displays:

```text
Checksums match: True
```

### 8.4 Run Spark processing and PostgreSQL loading

Run the processing profile:

```cmd
docker compose --profile processing up --build --abort-on-container-exit
```

This command builds and runs the Spark and loader services.

The processing sequence is:

1. Spark reads the raw Parquet dataset from the mounted raw-data directory.
2. Invalid records are filtered.
3. Clean records are aggregated by year, month, and pickup location.
4. Spark writes the aggregated results as Parquet files to `data/processed/taxi_location_features/`.
5. The loader reads the processed Parquet output.
6. The loader creates the PostgreSQL table if it does not already exist.
7. The aggregated records are inserted or updated in PostgreSQL.

The loader waits for Spark to complete successfully before starting.

## 9. PostgreSQL Database Verification

The PostgreSQL database uses:

- Database name: `nyc_taxi`
- Username: `taxi_user`
- Table name: `taxi_location_features`

The table stores aggregated taxi trip features, including:

- Year and month
- Pickup location ID
- Total number of trips
- Average trip distance
- Average fare amount
- Average tip amount
- Average total amount
- Total revenue
- First and last pickup timestamps

To verify the number of records, connect to PostgreSQL and execute:

```sql
SELECT COUNT(*) FROM taxi_location_features;
```

The completed project validation produced **257 aggregated feature records** in PostgreSQL.

## 10. Running Automated Tests

Start the supporting services if they are not already running:

```cmd
docker compose up -d
```

Activate the Python virtual environment:

```cmd
.venv\Scripts\activate
```

Run the automated tests:

```cmd
python -m pytest tests -v
```

The test directory contains:

- `test_connections.py` – tests service connections.
- `test_data_quality.py` – tests data quality.

During project validation, all seven automated tests passed.

## 11. Processing Results

The January 2024 dataset produced the following results:

| Processing stage | Number of records |
|---|---:|
| Original dataset | 2,964,624 |
| Cleaned dataset | 2,869,641 |
| Aggregated feature records | 257 |
| Records loaded into PostgreSQL | 257 |

The results demonstrate successful data cleaning, aggregation, and database loading.

## 12. Data Integrity and Reliability

Data integrity is verified using SHA-256 checksums.

The checksum of the original local Parquet file is compared with the checksum of the object downloaded from MinIO. Matching checksums confirm that the uploaded object matches the original dataset.

Additional reliability measures include:

- PostgreSQL health checks in Docker Compose.
- Service dependencies between Spark and the loader.
- Automated connection and data-quality tests.
- Separation of raw and processed data.
- Database primary-key constraints.
- Conflict handling during database loading.

## 13. Troubleshooting

**Docker services do not start**

- Ensure Docker Desktop is running.
- Check the service status:

```cmd
docker compose ps
```

- View service logs:

```cmd
docker compose logs
```

**Dataset file cannot be found**

- Check that the dataset is located in `data/raw/`.
- Verify the filename is `yellow_tripdata_2024-01.parquet`.

**MinIO upload fails**

- Ensure MinIO is running.
- Check the `.env` credentials and endpoint.
- Verify that the dataset exists in the expected directory.

**PostgreSQL connection fails**

- Ensure PostgreSQL is running and healthy.
- Check the `POSTGRES_PASSWORD` variable.
- Inspect the PostgreSQL logs:

```cmd
docker compose logs postgres
```

**Python dependencies are missing**

Run:

```cmd
pip install -r requirements.txt
```

## 14. Future Improvements

Possible future improvements include:

- Automating the complete ingestion-to-processing workflow.
- Improving monitoring and error handling.
- Extending documentation and deployment instructions.
- Introducing a real-time streaming pipeline using Apache Kafka and Spark Structured Streaming.

## 15. Conclusion

The project successfully demonstrates a batch data engineering pipeline using Python, MinIO, Apache Spark, PostgreSQL, and Docker Compose.

The January 2024 NYC Yellow Taxi dataset was processed, its integrity was verified, and 257 aggregated feature records were loaded into PostgreSQL.

All seven automated tests passed during project validation.

The implementation demonstrates data ingestion, distributed data processing, data integrity verification, database integration, and container orchestration.