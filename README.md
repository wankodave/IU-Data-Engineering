\# Smart City Environmental Monitoring – Data Engineering Project



\*\*Student:\*\* Pedol Dave Wanko Tegantchouang  

\*\*Matriculation Number:\*\* UPS10813922  

\*\*University:\*\* IU International University of Applied Sciences



\## 1. Project Overview



This project develops a batch data processing pipeline for environmental sensor measurements collected from Sensor.Community.



The objective is to import, validate, transform, and store environmental data reliably in MongoDB.



The prototype processes measurements from three BME280 sensors recorded on 11 October 2026.



\## 2. Dataset



\*\*Source:\*\* Sensor.Community



| Sensor ID | Measurements |

|---|---:|

| 141 | 520 |

| 163 | 504 |

| 498 | 541 |

| \*\*Total\*\* | \*\*1,565\*\* |



Each CSV file contains environmental measurements, including temperature, humidity, atmospheric pressure, timestamps, and sensor location information.



\## 3. Technologies



\- Python 3.14

\- MongoDB 7

\- Docker Desktop

\- PyMongo

\- Git and GitHub



\## 4. System Architecture



The data pipeline follows these steps:



1\. Read the CSV files using Python.

2\. Validate and transform the sensor measurements.

3\. Convert timestamps and numerical values into appropriate data types.

4\. Insert the measurements into MongoDB in batches.

5\. Prevent duplicate records using a unique sensor ID and timestamp index.

6\. Generate an import summary.



\## 5. Project Structure



```text

IU\_Data\_Engineering/

├── data/

│   ├── 2026-10-11\_bme280\_sensor\_141.csv

│   ├── 2026-10-11\_bme280\_sensor\_163.csv

│   └── 2026-10-11\_bme280\_sensor\_498.csv

├── import\_data.py

├── requirements.txt

├── .gitignore

└── README.md

```



The `data/` folder and local Python virtual environment are excluded from Git tracking.



\## 6. Installation and Execution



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

python import\_data.py

```



Enter the MongoDB password when prompted.



The script connects to the local MongoDB database `smart\_city` and stores measurements in the `measurements` collection.



\## 7. Reliability Testing



Three tests were performed.



\*\*Test 1 – Initial Data Import\*\*



All 1,565 sensor measurements were successfully imported into MongoDB, with zero invalid records.



\*\*Test 2 – Duplicate Prevention\*\*



The import script was executed again using the same CSV files.



Results:



\- New records: 0

\- Already existing records: 1,565

\- MongoDB total: 1,565



This demonstrates idempotent processing for the tested dataset.



\*\*Test 3 – Recovery of a Missing Record\*\*



One measurement was deliberately deleted from the local MongoDB collection.



After restarting the import script, the missing measurement was restored.



Results:



\- New records: 1

\- Already existing records: 1,564

\- MongoDB total: 1,565



This demonstrates recovery of a missing record through repeatable batch imports.



\## 8. Data Persistence Test



The prototype successfully demonstrates a reliable batch-processing pipeline for environmental sensor data.



Python handles data ingestion, validation, and transformation, while MongoDB provides persistent storage and duplicate prevention.



The tests confirm successful ingestion, idempotent reprocessing, and recovery of a missing measurement.



Further improvements could include automated testing, structured logging, monitoring, and containerization of the Python application.

## Data Persistence and Idempotency Tests

The MongoDB container was restarted to verify data persistence using a Docker volume.

After restarting the container, all 1,565 sensor measurements remained available in the database.

The Python import script was executed again to verify idempotency.

Results:
- Total CSV rows: 1,565
- Invalid rows: 0
- New records: 0
- Existing records: 1,565

These tests confirm that MongoDB data persists after a container restart and that repeated imports do not create duplicate sensor measurements.

