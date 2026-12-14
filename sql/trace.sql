\echo '== Did every row in each file land? (file rows vs loaded rows) =='
SELECT r.run_id, r.file_rows,
       (SELECT count(*) FROM raw.rides x WHERE x.run_id = r.run_id)
     + (SELECT count(*) FROM raw.station_status x WHERE x.run_id = r.run_id) AS loaded_rows
FROM raw.load_runs r ORDER BY r.run_id;

\echo '== Rows per source, file and run =='
SELECT 'rides' AS source, source_file, left(source_sha256, 12) AS sha256_start, run_id, count(*) AS rows
FROM raw.rides GROUP BY source_file, source_sha256, run_id
UNION ALL
SELECT 'station_status', source_file, left(source_sha256, 12), run_id, count(*)
FROM raw.station_status GROUP BY source_file, source_sha256, run_id
ORDER BY source;

\echo '== Who loaded ride R-1042? =='
SELECT ride_id, ended_at, source_file, source_line, left(source_sha256, 12) AS sha256_start, run_id
FROM raw.rides WHERE ride_id = 'R-1042' ORDER BY source_line;

\echo '== Where did station JC009 come from? =='
SELECT station_id, record->>'num_bikes_available' AS bikes, source_file, source_path, run_id
FROM raw.station_status WHERE station_id = 'JC009';
