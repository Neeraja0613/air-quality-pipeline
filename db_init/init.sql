CREATE SCHEMA IF NOT EXISTS public;
CREATE SCHEMA IF NOT EXISTS audit;

-- Stations
CREATE TABLE IF NOT EXISTS public.stations (
    station_code TEXT PRIMARY KEY,
    station_name TEXT,
    latitude FLOAT,
    longitude FLOAT,
    country_name TEXT
);

-- Measurements
CREATE TABLE IF NOT EXISTS public.measurements (
    id SERIAL PRIMARY KEY,
    station_code TEXT,
    pollutant TEXT,
    value FLOAT,
    measurement_timestamp TIMESTAMP,
    UNIQUE(station_code, pollutant, measurement_timestamp)
);

-- Lineage
CREATE TABLE IF NOT EXISTS audit.lineage_log (
    id SERIAL PRIMARY KEY,
    pipeline_run_id TEXT,
    source_file_name TEXT,
    transformation_step TEXT,
    station_code TEXT,
    measurement_timestamp TIMESTAMP
);

-- Failures
CREATE TABLE IF NOT EXISTS audit.quality_failures (
    id SERIAL PRIMARY KEY,
    station_code TEXT,
    pollutant TEXT,
    value FLOAT,
    reason TEXT
);