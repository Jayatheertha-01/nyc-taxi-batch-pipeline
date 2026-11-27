from pathlib import Path
import pyarrow.compute as pc
import pyarrow.parquet as pq

# Locate the NYC Taxi dataset
file_path = Path("data/raw/yellow_tripdata_2024-01.parquet")

if not file_path.exists():
    raise FileNotFoundError(f"Dataset not found: {file_path}")

# Read Parquet metadata
parquet_file = pq.ParquetFile(file_path)
metadata = parquet_file.metadata
schema = parquet_file.schema_arrow

print("NYC TAXI DATASET INSPECTION")
print("---------------------------")
print(f"File: {file_path.name}")
print(f"Number of rows: {metadata.num_rows:,}")
print(f"Number of columns: {metadata.num_columns}")
print(f"File size: {file_path.stat().st_size / (1024 * 1024):.2f} MB")

print("\nCOLUMN NAMES:")
for column in schema.names:
    print("-", column)

# Check available time columns
time_columns = [
    col for col in [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime"
    ]
    if col in schema.names
]

print("\nTIME COLUMNS:", time_columns)

# Inspect the date range
table = parquet_file.read(columns=time_columns)

for column in time_columns:
    values = table[column].combine_chunks()
    
    minimum = pc.min(values).as_py()
    maximum = pc.max(values).as_py()
    print(f"{column}: {minimum} to {maximum}")

print("\nDATASET INSPECTION COMPLETED")