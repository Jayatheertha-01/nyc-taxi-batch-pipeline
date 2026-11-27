from pathlib import Path
import hashlib
import boto3
from botocore.config import Config
from dotenv import load_dotenv
import os

load_dotenv()

# Dataset location
file_path = Path("data/raw/yellow_tripdata_2024-01.parquet")

# MinIO configuration
s3 = boto3.client(
    "s3",
    endpoint_url=os.getenv("MINIO_ENDPOINT", "http://localhost:9000"),
    aws_access_key_id=os.getenv("MINIO_ROOT_USER"),
    aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD"),
    config=Config(signature_version="s3v4"),
    region_name="us-east-1"
)

bucket_name = "nyc-taxi-raw"
object_key = "2024/01/yellow_tripdata_2024-01.parquet"

# Calculate SHA-256 checksum
sha256 = hashlib.sha256()

with open(file_path, "rb") as file:
    for chunk in iter(lambda: file.read(1024 * 1024), b""):
        sha256.update(chunk)

local_checksum = sha256.hexdigest()

# Upload to MinIO
s3.upload_file(
    str(file_path),
    bucket_name,
    object_key
)

# Verify uploaded object
result = s3.head_object(
    Bucket=bucket_name,
    Key=object_key
)

print("MINIO UPLOAD COMPLETED")
print("----------------------")
print(f"Bucket: {bucket_name}")
print(f"Object: {object_key}")
print(f"Uploaded size: {result['ContentLength']:,} bytes")
print(f"SHA-256: {local_checksum}")

# Download uploaded object into memory and verify checksum
response = s3.get_object(
    Bucket=bucket_name,
    Key=object_key
)

downloaded_checksum = hashlib.sha256()

for chunk in iter(
    lambda: response["Body"].read(1024 * 1024),
    b""
):
    downloaded_checksum.update(chunk)

minio_checksum = downloaded_checksum.hexdigest()

print("\nINTEGRITY VERIFICATION")
print("----------------------")
print(f"Local checksum: {local_checksum}")
print(f"MinIO checksum: {minio_checksum}")
if local_checksum != minio_checksum:
    raise ValueError("ERROR: MinIO file integrity verification failed!")
print("Checksums match: True")