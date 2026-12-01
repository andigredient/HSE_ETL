CREATE SCHEMA IF NOT EXISTS raw;

CREATE TABLE IF NOT EXISTS raw.weather_hourly (
    location      TEXT        NOT NULL,
    ts            TIMESTAMPTZ NOT NULL,
    temperature_c NUMERIC(6, 3),
    rain_mm       NUMERIC(6, 3),
    loaded_at     TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (location, ts)
);