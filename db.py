"""Prepared connection helpers. You do not need to change this file."""
import csv
import hashlib
import json
import os
import uuid
from datetime import datetime
from pathlib import Path

import psycopg

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://de:de@localhost:5432/bikes")


def connect():
    """One connection = one transaction. It commits on success and rolls back on error."""
    return psycopg.connect(DATABASE_URL)


def start_run(conn, loader):
    """Record this load in raw.load_runs and return its run ID."""
    run_id = f"{loader}-{datetime.now():%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:4]}"  # unique, even for two runs in one second
    conn.execute("INSERT INTO raw.load_runs (run_id, loader) VALUES (%s, %s)", (run_id, loader))
    return run_id


def count_records(path):
    """Count the records in the input file on its own, separately from the loader.
    CSV: data lines (the header is not a record). JSON: items in the first list found."""
    if str(path).endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as f:
            return sum(1 for _ in csv.DictReader(f))
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    while isinstance(doc, dict):
        doc = next(v for v in doc.values() if isinstance(v, (dict, list)))
    return len(doc)


def finish_run(conn, run_id, file_rows):
    """Record how many records the input file held, so it can be compared with what landed."""
    conn.execute("UPDATE raw.load_runs SET file_rows = %s WHERE run_id = %s", (file_rows, run_id))


def source_name(path):
    """The file path as plain text with forward slashes, the same on Mac, Linux and Windows.
    psycopg cannot insert a Path object, so always store this text instead."""
    return Path(path).as_posix()


def file_sha256(path):
    """Fingerprint of the exact input bytes. Same bytes, same hash."""
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()
