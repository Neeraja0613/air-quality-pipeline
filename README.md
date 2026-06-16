# 🌍 Air Quality Data Pipeline

## 📌 Overview

This project implements a **multi-source data pipeline** to process air quality data.
The pipeline ingests, enriches, validates, and loads data into a PostgreSQL database while maintaining **data lineage** and handling **data quality checks**.

---

## ⚙️ Tech Stack

* Python (Pandas, Requests, SQLAlchemy)
* Docker & Docker Compose
* PostgreSQL
* Flask (Mock API)
* Great Expectations (structure only)

---

## 🏗️ Architecture

The system consists of three main services:

1. **PostgreSQL**

   * Stores final processed data and audit logs
2. **Mock API**

   * Provides station metadata (name, latitude, longitude)
3. **Pipeline Service**

   * Reads CSV data
   * Enriches using API
   * Validates data
   * Loads into database

---

## 📂 Project Structure

```
air_quality_pipeline/
│
├── data/
│   └── raw/
│       └── measurements/
│           └── sample.csv
│
├── pipeline/
│   ├── main.py
│   └── Dockerfile
│
├── mock_api/
│   ├── app.py
│   └── Dockerfile
│
├── db_init/
│   └── init.sql
│
├── great_expectations/
│   ├── great_expectations.yml
│   └── expectations/
│
├── docker-compose.yml
├── .env
├── .env.example
├── submission.json
└── README.md
```

---

## 🚀 How to Run

### 1. Clone / Open Project

```bash
cd air_quality_pipeline
```

### 2. Start Services

```bash
docker-compose up --build
```

### 3. Check Logs

```bash
docker-compose logs pipeline
```

Expected output:

```
Pipeline completed successfully
```

---

## 🔌 API Endpoint

Test the mock API:

```bash
curl http://localhost:8000/stations/STA_01
```

Response:

```json
{
  "station_code": "STA_01",
  "station_name": "Berlin Mitte",
  "latitude": 52.52,
  "longitude": 13.405
}
```

---

## 🗄️ Database Schema

### Public Schema

* `stations` → station metadata
* `measurements` → validated air quality data

### Audit Schema

* `lineage_log` → tracks data flow
* `quality_failures` → stores failed records

---

## 🔄 Pipeline Steps

### 1. Ingestion

* Reads CSV files from `/data/raw/measurements`
* Adds lineage:

  * `pipeline_run_id`
  * `source_file_name`
  * `ingestion_timestamp`

---

### 2. Enrichment

* Fetches station metadata from API
* Adds:

  * station_name
  * latitude, longitude
* Assigns country based on coordinates

---

### 3. Validation

* Rule applied:

  * PM2.5 > 15 → invalid
* Invalid records:

  * Stored in `audit.quality_failures`
* Valid records:

  * Passed to next stage

---

### 4. Loading

* Valid data → `public.measurements`
* Stations → `public.stations`
* Lineage → `audit.lineage_log`

---

## ✅ Data Quality Example

| Station | Pollutant | Value | Result   |
| ------- | --------- | ----- | -------- |
| STA_01  | PM2.5     | 10    | ✅ Valid  |
| STA_01  | PM2.5     | 25    | ❌ Failed |

---

## 🔁 Idempotency

* Tables are truncated before each run
* Ensures no duplicate data

---

## 📊 Sample Output

### Stations

* STA_01 → Germany
* STA_02 → France

### Measurements

* Only valid records are stored

### Failures

* PM2.5 > 15 stored separately

---

## 📁 Additional Files

### `.env.example`

Contains required environment variables.

### `submission.json`

Used for evaluation verification.

---

## 🎯 Key Features

* Multi-source data integration (CSV + API)
* Data enrichment
* Data validation
* Data lineage tracking
* Docker-based deployment
* Idempotent pipeline

---

## 🏁 Conclusion

This project demonstrates how to build a **production-style data pipeline** with validation, enrichment, and audit tracking using modern data engineering practices.

---
