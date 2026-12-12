--STG
CREATE SCHEMA IF NOT EXISTS stg;
CREATE TABLE IF NOT EXISTS stg.weather_raw (
    batch_id    TEXT NOT NULL,
    location    TEXT NOT NULL,
    payload     JSONB NOT NULL,
    loaded_at   TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (batch_id, location)
);

--ODS
CREATE SCHEMA IF NOT EXISTS ods;
CREATE TABLE IF NOT EXISTS ods.weather_hourly (
    location      TEXT NOT NULL,
    ts            TIMESTAMPTZ NOT NULL,
    temperature_c NUMERIC(6,3),
    rain_mm       NUMERIC(6,3),
    loaded_at     TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (location, ts)
);