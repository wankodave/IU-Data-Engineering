
import os
import csv
from pathlib import Path
from datetime import datetime, timezone
from getpass import getpass
from urllib.parse import quote_plus

from pymongo import MongoClient, UpdateOne


# -----------------------------------
# 1. Project configuration
# -----------------------------------

BASE_FOLDER = Path(__file__).resolve().parent
DATA_FOLDER = BASE_FOLDER / "data"

FILES = [
    "2026-10-11_bme280_sensor_141.csv",
    "2026-10-11_bme280_sensor_163.csv",
    "2026-10-11_bme280_sensor_498.csv",
]

BATCH_SIZE = 100


# -----------------------------------
# 2. MongoDB connection
# -----------------------------------

password = os.getenv("MONGO_PASSWORD")

if not password:
    password = getpass("Enter MongoDB password: ")

mongo_host = os.getenv("MONGO_HOST", "127.0.0.1")

mongo_uri = (
    "mongodb://iuadmin:"
    + quote_plus(password)
    + f"@{mongo_host}:27017/?authSource=admin"
)

client = MongoClient(
    mongo_uri,
    serverSelectionTimeoutMS=5000,
)

db = client["smart_city"]
collection = db["measurements"]


# -----------------------------------
# 3. Data transformation
# -----------------------------------

def optional_float(value):
    """Convert a CSV value to float or None."""
    if value is None or value.strip() == "":
        return None

    return float(value)


def transform(row):
    """Validate and transform one sensor measurement."""

    sensor_id = int(row["sensor_id"])

    timestamp = datetime.fromisoformat(
        row["timestamp"].strip().replace("Z", "+00:00")
    )

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    else:
        timestamp = timestamp.astimezone(timezone.utc)

    temperature = optional_float(row["temperature"])
    humidity = optional_float(row["humidity"])
    pressure = optional_float(row["pressure"])

    # Check required measurements
    if (
        temperature is None
        or humidity is None
        or pressure is None
    ):
        raise ValueError("Missing essential measurement")

    if not 0 <= humidity <= 100:
        raise ValueError("Humidity outside 0-100%")

    if pressure <= 0:
        raise ValueError("Invalid pressure")

    return {
        "sensor_id": sensor_id,
        "sensor_type": row["sensor_type"],
        "location": row["location"],
        "lat": optional_float(row["lat"]),
        "lon": optional_float(row["lon"]),
        "timestamp": timestamp,
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "altitude": optional_float(row["altitude"]),
        "pressure_sealevel": optional_float(
            row["pressure_sealevel"]
        ),
    }


# -----------------------------------
# 4. Batch import
# -----------------------------------

def import_batch(operations):
    """Insert new measurements without duplicating existing ones."""

    if not operations:
        return 0, 0

    result = collection.bulk_write(
        operations,
        ordered=True
    )

    inserted = result.upserted_count
    existing = len(operations) - inserted

    return inserted, existing


# -----------------------------------
# 5. Main program
# -----------------------------------

def main():

    print("\nConnecting to MongoDB...")

    client.admin.command("ping")
    print("Connected to MongoDB!")

    # Prevent duplicate sensor-timestamp combinations
    collection.create_index(
        [("sensor_id", 1), ("timestamp", 1)],
        unique=True
    )

    total_read = 0
    total_invalid = 0
    total_inserted = 0
    total_existing = 0

    for filename in FILES:

        file_path = DATA_FOLDER / filename

        print(f"\nProcessing: {filename}")

        if not file_path.is_file():
            raise FileNotFoundError(
                f"CSV file not found: {file_path}"
            )

        operations = []
        file_read = 0
        file_invalid = 0
        file_inserted = 0
        file_existing = 0

        with file_path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(
                file,
                delimiter=";"
            )

            for row in reader:

                file_read += 1
                total_read += 1

                try:
                    document = transform(row)

                except (ValueError, KeyError, TypeError) as error:
                    total_invalid += 1
                    file_invalid += 1

                    print(
                        f"Invalid row {file_read}: {error}"
                    )
                    continue

                operation = UpdateOne(
                    {
                        "sensor_id": document["sensor_id"],
                        "timestamp": document["timestamp"],
                    },
                    {
                        "$setOnInsert": document
                    },
                    upsert=True
                )

                operations.append(operation)

                # Import 100 measurements at a time
                if len(operations) >= BATCH_SIZE:

                    inserted, existing = import_batch(
                        operations
                    )

                    file_inserted += inserted
                    file_existing += existing

                    operations.clear()

            # Import remaining measurements
            if operations:

                inserted, existing = import_batch(
                    operations
                )

                file_inserted += inserted
                file_existing += existing

        total_inserted += file_inserted
        total_existing += file_existing

        print(f"Rows read: {file_read}")
        print(f"Invalid rows: {file_invalid}")
        print(f"New records: {file_inserted}")
        print(f"Already existing: {file_existing}")

    # -----------------------------------
    # 6. Final report
    # -----------------------------------

    print("\n-----------------------------")
    print("       IMPORT SUMMARY")
    print("-----------------------------")

    print(f"Rows read: {total_read}")
    print(f"Invalid rows: {total_invalid}")
    print(f"New records: {total_inserted}")
    print(f"Already existing: {total_existing}")

    print(
        f"MongoDB total: "
        f"{collection.count_documents({})}"
    )

    print("-----------------------------")
    print("Import completed successfully!")


if __name__ == "__main__":
    try:
        main()
    finally:
        client.close()
