import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()


def get_connection():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        database=os.getenv("POSTGRES_DB", "nyc_taxi"),
        user=os.getenv("POSTGRES_USER", "taxi_user"),
        password=os.getenv("POSTGRES_PASSWORD"),
    )


def test_feature_table_contains_records():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM taxi_location_features"
            )
            total = cursor.fetchone()[0]

            assert total > 0
    finally:
        connection.close()


def test_all_records_are_for_january_2024():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM taxi_location_features
                WHERE year != 2024 OR month != 1
            """)

            invalid_records = cursor.fetchone()[0]

            assert invalid_records == 0
    finally:
        connection.close()


def test_trip_counts_are_positive():
    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT COUNT(*)
                FROM taxi_location_features
                WHERE total_trips <= 0
            """)

            invalid_records = cursor.fetchone()[0]

            assert invalid_records == 0
    finally:
        connection.close()