CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE raw.load_runs (
    run_id     text PRIMARY KEY,
    loader     text NOT NULL,
    file_rows  integer,          -- records in the input file, set by finish_run()
    started_at timestamptz NOT NULL DEFAULT now()
);

-- One row per line of the trip CSV. Values kept as text, exactly as sent.
CREATE TABLE raw.rides (
    ride_id            text,
    started_at         text,
    ended_at           text,
    start_station_name text,
    member_casual      text,
    source_file        text,
    source_line        integer,
    source_sha256      text,
    run_id             text REFERENCES raw.load_runs (run_id),
    loaded_at          timestamptz NOT NULL DEFAULT now()
);

-- One row per station in the saved GBFS-style station_status response.
CREATE TABLE raw.station_status (
    station_id    text,
    record        jsonb,
    source_file   text,
    source_path   text,
    source_sha256 text,
    run_id        text REFERENCES raw.load_runs (run_id),
    loaded_at     timestamptz NOT NULL DEFAULT now()
);
