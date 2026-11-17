# Smart City Environmental Monitoring – Data Engineering Project

**Student:** Pedol Dave Wanko Tegantchouang  
**Matriculation Number:** UPS10813922  
**University:** IU International University of Applied Sciences

## 1. Project Overview

This project develops a batch data processing pipeline for environmental sensor measurements collected from Sensor.Community.

The objective is to import, validate, transform, and store environmental data reliably in MongoDB.

The prototype processes measurements from three BME280 sensors recorded on 11 October 2026.

The project is developed in two phases:

- **Phase 1:** Implementation and reliability testing of a Python-based data ingestion pipeline using MongoDB.
- **Phase 2:** Containerization of the Python application and orchestration of the data pipeline using Docker Compose.

## 2. Dataset

**Source:** Sensor.Community

| Sensor ID | Measurements |
|-----------|-------------:|
| 141 | 520 |
| 163 | 504 |
| 498 | 541 |
| **Total** | **1,565** |

Each CSV file contains environmental measurements, including temperature, humidity, atmospheric pressure, timestamps, and sensor location information.

## 3. Technologies

- Python 3.14
- MongoDB 7
- Docker Desktop
- Docker Compose
- PyMongo
- Git and GitHub

## 4. System Architecture

The data pipeline follows these steps:

1. Read the CSV files using Python.
2. Validate and transform the sensor measurements.
3. Convert timestamps and numerical values into appropriate data types.
4. Insert the measurements into MongoDB in batches of 100.
5. Prevent duplicate records using a unique index on sensor ID and timestamp.
6. Generate an import summary.

In Phase 2, Docker Compose manages two separate services:

- **mongodb:** MongoDB database with persistent storage.
- **importer:** Python application responsible for processing and importing the sensor measurements.

The importer communicates with MongoDB through the internal Docker network using the service hostname `mongodb`.

## 5. Project Structure

```text
IU_Data_Engineering/
├── data/
│   ├── 2026-10-11_bme280_sensor_141.csv
│   ├── 2026-10-11_bme280_sensor_163.csv
│   └── 2026-10-11_bme280_sensor_498.csv
├── import_data.py
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── .gitignore
├── .env
└── README.md
```

The `data/` folder, `.env` file, and local Python virtual environment are excluded from Git tracking.

The `.env` file is used locally to provide the MongoDB password and must not be committed to GitHub.

## 6. Installation and Execution

### 6.1 Local Execution – Phase 1

The project requires Python, Docker Desktop, and a running MongoDB container.

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Place the three CSV files in the `data/` directory.

Start the existing MongoDB container:

```bash
docker start iu-mongodb
```

Run the import script:

```bash
python import_data.py
```

Enter the MongoDB password when prompted.

The script connects to the local MongoDB database `smart_city` and stores measurements in the `measurements` collection.

### 6.2 Docker Compose Execution – Phase 2

Phase 2 introduces a Dockerfile and Docker Compose configuration to execute the Python data importer inside a container.

Create a local `.env` file containing:

```env
MONGO_PASSWORD=your_secure_password
```

Build the Python importer image:

```bash
docker compose build
```

Start the MongoDB service:

```bash
docker compose up -d mongodb
```

Run the containerized Python importer:

```bash
docker compose --profile import run --rm importer
```

The importer connects to MongoDB using the Docker service hostname `mongodb`.

MongoDB stores its data in the named Docker volume `mongo_compose_data`.

The MongoDB service is exposed locally on port `27018`, while the containers communicate internally through port `27017`.

The CSV files are mounted into the importer container in read-only mode.

## 7. Reliability Testing – Phase 1

Three tests were performed.

### Test 1 – Initial Data Import

All 1,565 sensor measurements were successfully imported into MongoDB, with zero invalid records.

### Test 2 – Duplicate Prevention

The import script was executed again using the same CSV files.

Results:

- New records: 0
- Already existing records: 1,565
- MongoDB total: 1,565

This demonstrates idempotent processing for the tested dataset.

### Test 3 – Recovery of a Missing Record

One measurement was deliberately deleted from the local MongoDB collection.

After restarting the import script, the missing measurement was restored.

Results:

- New records: 1
- Already existing records: 1,564
- MongoDB total: 1,565

This demonstrates recovery of a missing record through repeatable batch imports.

## 8. Data Persistence and Idempotency Tests – Phase 1

The original MongoDB container was restarted to verify data persistence using a Docker volume.

After restarting the container, all 1,565 sensor measurements remained available in the database.

The Python import script was executed again to verify idempotency.

Results:

- Total CSV rows: 1,565
- Invalid rows: 0
- New records: 0
- Existing records: 1,565

These tests confirm that MongoDB data persists after a container restart and that repeated imports do not create duplicate sensor measurements.

## 9. Docker Compose Deployment and Testing – Phase 2

Phase 2 extends the original data pipeline by introducing containerized execution and service orchestration.

### 9.1 Docker Image Build

A Dockerfile was created using the `python:3.14-slim` base image.

The image installs the required Python dependencies and includes the data import application.

The Docker image was successfully built using:

```bash
docker compose build
```

### 9.2 MongoDB Container Deployment

The MongoDB service was started using:

```bash
docker compose up -d mongodb
```

Docker Compose created the required network and persistent storage volume.

The MongoDB container started successfully.

### 9.3 Containerized Data Import

The Python importer was executed inside a Docker container using:

```bash
docker compose --profile import run --rm importer
```

The initial containerized import processed all three CSV files.

Results:

- Rows read: 1,565
- Invalid rows: 0
- New records: 1,565
- Already existing: 0
- MongoDB total: 1,565

This confirms that the containerized Python application can connect to MongoDB and import environmental sensor measurements.

### 9.4 Idempotency Test

The containerized importer was executed again using the same CSV files.

Results:

- Rows read: 1,565
- Invalid rows: 0
- New records: 0
- Already existing: 1,565
- MongoDB total: 1,565

The results confirm that repeated execution does not create duplicate sensor measurements.

### 9.5 Data Persistence Test

The MongoDB service was restarted using:

```bash
docker compose restart mongodb
```

After restarting MongoDB, the importer was executed again.

Results:

- Rows read: 1,565
- Invalid rows: 0
- New records: 0
- Already existing: 1,565
- MongoDB total: 1,565

All 1,565 measurements remained available after the MongoDB container restart.

This demonstrates data persistence through the Docker named volume.

## 10. Conclusion

The project successfully demonstrates a reliable batch-processing pipeline for environmental sensor data.

During Phase 1, Python was used to ingest, validate, transform, and import environmental measurements into MongoDB. Reliability tests confirmed successful ingestion, idempotent processing, recovery of a missing measurement, and data persistence.

During Phase 2, the Python application was containerized and integrated with MongoDB using Docker Compose.

The containerized pipeline successfully processed 1,565 measurements and demonstrated correct communication between services, duplicate prevention, and persistent data storage.

Further improvements could include automated unit and integration tests, structured logging, monitoring, and automated deployment workflows.
