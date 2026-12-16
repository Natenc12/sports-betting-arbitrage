-- DuckDB. Supply props(game_id, start_time) from the full archive, before grading.
-- A widely separated pair of starts is a reason to check the fixtures individually.
SELECT game_id,
       min(start_time) AS earliest_utc,
       max(start_time) AS latest_utc,
       count(DISTINCT start_time) AS starts,
       max(start_time) - min(start_time) > INTERVAL '6 hours' AS review
FROM props
GROUP BY game_id
ORDER BY game_id
