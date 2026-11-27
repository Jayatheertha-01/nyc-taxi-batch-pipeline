
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    count,
    avg,
    sum as spark_sum,
    min as spark_min,
    max as spark_max,
    month,
    year,
    round as spark_round
)

# 1. Start Spark
spark = (
    SparkSession.builder
    .appName("NYC-Taxi-Batch-Pipeline")
    .master("local[*]")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

# 2. Read the source dataset
input_file = "/app/data/raw/yellow_tripdata_2024-01.parquet"

print("Reading NYC Taxi dataset...")

df = spark.read.parquet(input_file)

print(f"Original record count: {df.count():,}")

# 3. Select required columns
df = df.select(
    "VendorID",
    "tpep_pickup_datetime",
    "tpep_dropoff_datetime",
    "passenger_count",
    "trip_distance",
    "PULocationID",
    "DOLocationID",
    "fare_amount",
    "tip_amount",
    "total_amount"
)

# 4. Remove invalid records
clean_df = df.filter(
    (col("tpep_pickup_datetime").isNotNull()) &
    (col("tpep_dropoff_datetime").isNotNull()) &
    (col("tpep_pickup_datetime") >= "2024-01-01 00:00:00") &
    (col("tpep_pickup_datetime") < "2024-02-01 00:00:00") &
    (col("tpep_dropoff_datetime") >= col("tpep_pickup_datetime")) &
    (col("trip_distance") > 0) &
    (col("fare_amount") > 0) &
    (col("total_amount") > 0) &
    (col("PULocationID").isNotNull()) &
    (col("DOLocationID").isNotNull())
)

print(f"Clean record count: {clean_df.count():,}")

# 5. Create monthly and pickup-location aggregates
aggregated_df = (
    clean_df
    .withColumn("year", year(col("tpep_pickup_datetime")))
    .withColumn("month", month(col("tpep_pickup_datetime")))
    .groupBy("year", "month", "PULocationID")
    .agg(
        count("*").alias("total_trips"),
        spark_round(avg("trip_distance"), 2).alias("avg_trip_distance"),
        spark_round(avg("fare_amount"), 2).alias("avg_fare_amount"),
        spark_round(avg("tip_amount"), 2).alias("avg_tip_amount"),
        spark_round(avg("total_amount"), 2).alias("avg_total_amount"),
        spark_round(spark_sum("total_amount"), 2).alias("total_revenue"),
        spark_min("tpep_pickup_datetime").alias("first_pickup"),
        spark_max("tpep_pickup_datetime").alias("last_pickup")
    )
)

# 6. Save processed results
output_dir = "/app/data/processed/taxi_location_features"

aggregated_df.write.mode("overwrite").parquet(output_dir)

print("\nSPARK PROCESSING COMPLETED")
print("--------------------------")
print(f"Clean records: {clean_df.count():,}")
print(f"Aggregated groups: {aggregated_df.count():,}")
print(f"Output location: {output_dir}")

spark.stop()