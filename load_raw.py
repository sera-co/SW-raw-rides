"""Land the trip CSV and the saved station_status response in raw tables."""
import csv
import json

from db import connect, file_sha256, start_run

CSV_FILE = "inputs/rides_2026-03-02.csv"
JSON_FILE = "inputs/station_status_2026-03-02T0900.json"


def load_rides(conn, path, run_id):
    count = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            conn.execute(
                "INSERT INTO raw.rides (ride_id, started_at, ended_at, start_station_name, member_casual) "
                f"VALUES ('{row['ride_id']}', '{row['started_at']}', '{row['ended_at']}', "
                f"'{row['start_station_name']}', '{row['member_casual']}')"
            )
            count += 1
    return count


def load_status(conn, path, run_id):
    with open(path, encoding="utf-8") as f:
        stations = json.load(f)["data"]["stations"]
    for station in stations:
        conn.execute(
            "INSERT INTO raw.station_status (station_id, record) "
            f"VALUES ('{station['station_id']}', '{json.dumps(station)}')"
        )
    return len(stations)


if __name__ == "__main__":
    for name, loader, path in [("station_status", load_status, JSON_FILE), ("rides", load_rides, CSV_FILE)]:
        with connect() as conn:
            run_id = start_run(conn, name)
            rows = loader(conn, path, run_id)
            print(f"{name}: loaded {rows} rows from {path} (run {run_id})")
