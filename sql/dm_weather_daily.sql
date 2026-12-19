CREATE SCHEMA IF NOT EXISTS dm;

DROP TABLE IF EXISTS dm.weather_daily;

CREATE TABLE dm.weather_daily AS
SELECT
    location,
    (ts AT TIME ZONE 'UTC')::date              AS date,
    COUNT(*)                                    AS hours_in_day,
    ROUND(AVG(temperature_c), 3)               AS avg_temperature_c,
    ROUND(MIN(temperature_c), 3)               AS min_temperature_c,
    ROUND(MAX(temperature_c), 3)               AS max_temperature_c,
    ROUND(MAX(temperature_c) - MIN(temperature_c), 3) AS temperature_amplitude_c,
    ROUND(SUM(rain_mm), 3)                     AS total_rain_mm,
    COUNT(*) FILTER (WHERE rain_mm > 0)        AS rain_hours,
    NOW()                                       AS loaded_at
FROM ods.weather_hourly
WHERE location = 'berlin' AND temperature_c IS NOT NULL
GROUP BY location, (ts AT TIME ZONE 'UTC')::date
HAVING COUNT(*) = 24;

ALTER TABLE dm.weather_daily
    ADD PRIMARY KEY (location, date);

CREATE INDEX idx_weather_daily_date ON dm.weather_daily (date);