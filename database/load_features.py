from pathlib import Path
import os
import glob

import pyarrow.parquet as pq
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv

# Load database credentials
load_dotenv()

DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = os.getenv("POSTGRES_PORT", "5432")
DB_NAME = os.getenv("POSTGRES_DB", "nyc_taxi")
DB_USER = os.getenv("POSTGRES_USER", "taxi_user")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")

if not DB_PASSWORD:
    raise ValueError("POSTGRES_PASSWORD is missing from your .env file")

# Locate processed Parquet output
output_dir = Path("data/processed/taxi_location_features")
parquet_files = glob.glob(str(output_dir / "*.parquet"))

if not parquet_files:
    raise FileNotFoundError("No processed Parquet files found")

print("Reading processed Spark data...")

table = pq.read_table(parquet_files[0])
records = table.to_pylist()

print(f"Records to load: {len(records)}")

# Connect to PostgreSQL
connection = psycopg2.connect(
    host=DB_HOST,
    port=DB_PORT,
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD
)

try:
    with connection:
        with connection.cursor() as cursor:

            # Create table using the SQL file
            sql_file = Path("database/create_features_table.sql")
            cursor.execute(sql_file.read_text(encoding="utf-8"))

            # Prepare records for PostgreSQL
            values = [
                (
                    row["year"],
                    row["month"],
                    row["PULocationID"],
                    row["total_trips"],
                    row["avg_trip_distance"],
                    row["avg_fare_amount"],
                    row["avg_tip_amount"],
                    row["avg_total_amount"],
                    row["total_revenue"],
                    row["first_pickup"],
                    row["last_pickup"]
                )
                for row in records
            ]

            insert_sql = """
                INSERT INTO taxi_location_features (
                    year, month, pu_location_id, total_trips,
                    avg_trip_distance, avg_fare_amount,
                    avg_tip_amount, avg_total_amount,
                    total_revenue, first_pickup, last_pickup
                )
                VALUES %s
                ON CONFLICT (year, month, pu_location_id)
                DO UPDATE SET
                    total_trips = EXCLUDED.total_trips,
                    avg_trip_distance = EXCLUDED.avg_trip_distance,
                    avg_fare_amount = EXCLUDED.avg_fare_amount,
                    avg_tip_amount = EXCLUDED.avg_tip_amount,
                    avg_total_amount = EXCLUDED.avg_total_amount,
                    total_revenue = EXCLUDED.total_revenue,
                    first_pickup = EXCLUDED.first_pickup,
                    last_pickup = EXCLUDED.last_pickup
            """

            execute_values(cursor, insert_sql, values)

            cursor.execute(
                "SELECT COUNT(*) FROM taxi_location_features"
            )
            total_rows = cursor.fetchone()[0]

    print("\nPOSTGRESQL LOAD COMPLETED")
    print("-------------------------")
    print(f"Records loaded: {len(records)}")
    print(f"Rows in database table: {total_rows}")

finally:
    connection.close()