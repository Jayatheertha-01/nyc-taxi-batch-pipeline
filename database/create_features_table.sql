CREATE TABLE IF NOT EXISTS taxi_location_features (
    year INTEGER NOT NULL,
    month INTEGER NOT NULL,
    pu_location_id INTEGER NOT NULL,
    total_trips BIGINT,
    avg_trip_distance NUMERIC(10, 2),
    avg_fare_amount NUMERIC(10, 2),
    avg_tip_amount NUMERIC(10, 2),
    avg_total_amount NUMERIC(10, 2),
    total_revenue NUMERIC(14, 2),
    first_pickup TIMESTAMP,
    last_pickup TIMESTAMP,
    PRIMARY KEY (year, month, pu_location_id)
);