import os
import uuid
import pandas as pd
import requests
from sqlalchemy import create_engine, text
from datetime import datetime

# -------------------------------
# DB CONNECTION
# -------------------------------
DB_URL = "postgresql://admin:admin123@postgres:5432/airquality"
engine = create_engine(DB_URL)

# -------------------------------
# PIPELINE RUN ID
# -------------------------------
pipeline_run_id = str(uuid.uuid4())

# -------------------------------
# READ CSV FILES
# -------------------------------
data_path = "/app/data/raw/measurements"
files = [f for f in os.listdir(data_path) if f.endswith(".csv")]

df_list = []

for file in files:
    temp_df = pd.read_csv(f"{data_path}/{file}")
    temp_df["source_file_name"] = file
    df_list.append(temp_df)

df = pd.concat(df_list, ignore_index=True)

# -------------------------------
# INITIAL LINEAGE
# -------------------------------
df["pipeline_run_id"] = pipeline_run_id
df["ingestion_timestamp"] = datetime.now()
df["transformation_step"] = "ingestion"

# -------------------------------
# ENRICHMENT - API CALL
# -------------------------------
station_codes = df["station_code"].unique()
metadata = []

for code in station_codes:
    try:
        res = requests.get(f"http://mock_api:8000/stations/{code}")
        if res.status_code == 200:
            metadata.append(res.json())
    except:
        pass

meta_df = pd.DataFrame(metadata)

df = df.merge(meta_df, on="station_code", how="left")

# -------------------------------
# COUNTRY ENRICHMENT (SIMPLIFIED)
# -------------------------------
df["country_name"] = df["latitude"].apply(
    lambda x: "France" if pd.notnull(x) and x < 50 else "Germany"
)

df["transformation_step"] = "enrichment"

# -------------------------------
# DATA VALIDATION
# -------------------------------
valid = df[(df["pollutant"] != "PM2.5") | (df["value"] <= 15)].copy()
invalid = df[(df["pollutant"] == "PM2.5") & (df["value"] > 15)].copy()

# Add failure reason
invalid.loc[:, "reason"] = "who_threshold_exceeded"

# -------------------------------
# SAVE FAILURES
# -------------------------------
if not invalid.empty:
    invalid[["station_code", "pollutant", "value", "reason"]] \
        .to_sql("quality_failures", engine, schema="audit", if_exists="append", index=False)

# -------------------------------
# REMOVE DUPLICATES (IDEMPOTENCY)
# -------------------------------
valid = valid.drop_duplicates(
    subset=["station_code", "pollutant", "measurement_timestamp"]
)

# -------------------------------
# LOAD STATIONS (UPSERT SIMULATION)
# -------------------------------
stations_df = valid[
    ["station_code", "station_name", "latitude", "longitude", "country_name"]
].drop_duplicates()

with engine.begin() as conn:
    for _, row in stations_df.iterrows():
        conn.execute(text("""
            INSERT INTO public.stations (station_code, station_name, latitude, longitude, country_name)
            VALUES (:station_code, :station_name, :latitude, :longitude, :country_name)
            ON CONFLICT (station_code)
            DO UPDATE SET
                station_name = EXCLUDED.station_name,
                latitude = EXCLUDED.latitude,
                longitude = EXCLUDED.longitude,
                country_name = EXCLUDED.country_name;
        """), row.to_dict())

# -------------------------------
# LOAD MEASUREMENTS (NO DUPLICATES)
# -------------------------------
with engine.begin() as conn:
    for _, row in valid.iterrows():
        conn.execute(text("""
            INSERT INTO public.measurements (station_code, pollutant, value, measurement_timestamp)
            VALUES (:station_code, :pollutant, :value, :measurement_timestamp)
            ON CONFLICT (station_code, pollutant, measurement_timestamp)
            DO NOTHING;
        """), row.to_dict())

# -------------------------------
# FINAL LINEAGE
# -------------------------------
valid.loc[:, "transformation_step"] = "loaded"

valid[[
    "pipeline_run_id",
    "source_file_name",
    "transformation_step",
    "station_code",
    "measurement_timestamp"
]].to_sql("lineage_log", engine, schema="audit", if_exists="append", index=False)

# -------------------------------
# DONE
# -------------------------------
print("✅ Pipeline completed successfully")