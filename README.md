# EcoPulse Frankfurt (EPF-001) - Smart City Environmental Monitoring

**Student:** Pedol Dave Wanko Tegantchouang  
**Matriculation Number:** UPS10813922  
**University:** IU International University of Applied Sciences

## 1. Project Overview

EcoPulse Frankfurt (EPF-001) is a fictional municipal environmental monitoring project designed to support sustainable urban planning in Frankfurt am Main, Germany.

The project develops a reliable and portable batch data processing pipeline for environmental sensor measurements collected from Sensor.Community.

The objective is to import, validate, transform, and store environmental data reliably in MongoDB.

The prototype processes measurements from three BME280 sensors recorded on 11 October 2026.

The technical implementation has been developed in two phases:

- **Phase 1:** Implementation and reliability testing of a Python-based data ingestion pipeline using MongoDB.
- **Phase 2:** Containerization of the Python application and orchestration of the data pipeline using Docker Compose.

### 1.1 Municipal Scenario

The fictional municipal environmental department of Frankfurt aims to establish a reliable environmental monitoring platform to support urban planning and environmental decision-making.

The department requires historical measurements of temperature, humidity, and atmospheric pressure to identify environmental trends, compare different periods, and support future sustainability initiatives.

EcoPulse Frankfurt provides the data ingestion and storage layer of this proposed platform.

Frankfurt represents a fictional deployment scenario. The prototype datasets are not necessarily collected in Frankfurt.

### 1.2 Stakeholders and Expectations

Different stakeholders interact with the proposed system and have different expectations regarding reliability, completeness, accessibility, and reproducibility.

| Stakeholder | Roles and Responsibilities | Expectations |
|---|---|---|
| Municipal planners | Analyze historical environmental trends, compare seasonal variations, and support urban planning decisions. | Complete and accessible historical measurements with a proposed five-year data retention period. |
| Data analysts | Retrieve environmental measurements, perform statistical analyses, and generate reports. | Accurate measurements, consistent data formats, reproducible processing, and no duplicate records. |
| System operators | Execute batch imports, monitor import summaries and errors, maintain Docker containers, and recover missing measurements. | Reliable deployment, identifiable processing errors, persistent storage, and repeatable recovery procedures. |
| Application developers | Integrate stored environmental measurements into future dashboards, APIs, and alerting systems. | Consistent document structures, reliable data access, and extensibility for additional sensor types and attributes. |

### 1.3 Business Requirements and Success Criteria

The system is designed to address the following business and technical requirements:

- **Data completeness:** All valid measurements from the input datasets must be successfully stored in MongoDB.
- **Data accuracy:** Timestamps and numerical measurements must be validated and transformed into appropriate data types.
- **Duplicate prevention:** Repeated execution of the importer must not create duplicate measurements.
- **Reproducibility:** Processing the same input datasets repeatedly must produce the same logical database content.
- **Data persistence:** Stored measurements must remain available after restarting the MongoDB container.
- **Recoverability:** Missing measurements must be recoverable by reprocessing the original datasets.
- **Portability:** The application must be deployable using Docker Compose when the required datasets and environment configuration are provided.
- **Extensibility:** The database must accommodate additional sensor types and environmental attributes.
- **Historical data retention:** Municipal planners require a proposed minimum retention period of five years.

For the current prototype, successful implementation is demonstrated by:

- Successful ingestion of all 1,565 valid measurements.
- Zero duplicate records after repeated imports.
- Successful recovery of a deliberately deleted measurement.
- Preservation of all measurements after restarting MongoDB.
- Successful deployment from a fresh repository clone with the required datasets and configuration.

Missing valid records, duplicate measurements, failed recovery, or unexpected data loss are considered indicators of system failure.

The five-year retention period is a proposed business requirement and has not been validated through long-term testing.

Dashboards, APIs, automated alerts, advanced monitoring, and large-scale distributed deployment remain potential future extensions.

## 2. Dataset

**Source:** Sensor.Community

| Sensor ID | Measurements |
|-----------|-------------:|
| 141 | 520 |
| 163 | 504 |
| 498 | 541 |
| **Total** | **1,565** |

Each CSV file contains environmental measurements, including temperature, humidity, atmospheric pressure, timestamps, and sensor location information.

### 2.1 Dataset Availability

The environmental measurements used in this project originate from Sensor.Community (https://sensor.community/).

The prototype uses three BME280 sensor CSV files recorded on 11 October 2026:

- `2026-10-11_bme280_sensor_141.csv`
- `2026-10-11_bme280_sensor_163.csv`
- `2026-10-11_bme280_sensor_498.csv`

The datasets are not included in the GitHub repository. To reproduce the experiment, obtain the corresponding historical CSV files from the Sensor.Community data archive, if available, and place them in a local `data/` directory at the project root.

The Python importer expects these exact filenames and processes the files using a semicolon delimiter.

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

The system is designed as a data ingestion component that could support a larger smart city monitoring application. The stored measurements could subsequently be used by dashboards, environmental analytics services, or reporting tools.

These downstream applications are potential extensions and are not implemented in the current prototype.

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

Clone the repository:

```bash
git clone https://github.com/wankodave/IU-Data-Engineering.git
cd IU-Data-Engineering
```

Create the local `data/` directory and place the three required CSV files inside it.

Create a local `.env` file containing:

```env
MONGO_PASSWORD=your_secure_password
```

Replace `your_secure_password` with a secure password.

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

### 6.3 Reproducibility Verification

A fresh clone of the GitHub repository was created in a separate test directory to verify the deployment procedure.

The three CSV files were copied into the local `data/` directory because the datasets are excluded from Git tracking.

The Docker Compose configuration was validated, and the MongoDB service was started in the test environment.

The containerized importer successfully processed all 1,565 measurements.

A second execution confirmed that the records were not duplicated.

This test demonstrates that the application can be deployed from a fresh repository clone when the required CSV files, local environment configuration, and Docker Desktop are available.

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

A fresh-clone deployment test also demonstrated that the pipeline can be reproduced in a separate environment when the required datasets and configuration are provided.

The system could serve as the data ingestion layer of a larger smart city environmental monitoring platform.

Further improvements could include automated unit and integration tests, structured logging, monitoring, automated deployment workflows, and integration with environmental visualization dashboards.