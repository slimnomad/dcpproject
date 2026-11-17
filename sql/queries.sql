-- Busy locations, using pooled counts per minute to account for window length.
SELECT location, COUNT(*) AS windows,
       SUM(duration_minutes) AS minutes_observed,
       ROUND(SUM(cars + bikes + buses) * 1.0 / SUM(duration_minutes), 2)
           AS road_users_per_minute
FROM observations
GROUP BY location COLLATE NOCASE
ORDER BY road_users_per_minute DESC;

-- Weather and pedestrian activity. Observational association is not causation.
SELECT weather, COUNT(*) AS windows,
       ROUND(AVG(pedestrians * 1.0 / duration_minutes), 2)
           AS mean_window_pedestrians_per_minute
FROM observations
GROUP BY weather
ORDER BY mean_window_pedestrians_per_minute DESC;

-- Filtering and ordering: busiest wet-weather windows.
SELECT date, start_time, location, weather,
       ROUND((cars + bikes + buses) * 1.0 / duration_minutes, 2)
           AS road_users_per_minute
FROM observations
WHERE weather IN ('rain', 'drizzle')
ORDER BY road_users_per_minute DESC
LIMIT 10;
