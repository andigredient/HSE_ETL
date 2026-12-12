from datetime import datetime
import json

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values
import requests

from airflow.decorators import dag, task
from airflow.hooks.base import BaseHook


def get_conn():
    c = BaseHook.get_connection("target_postgres")
    return psycopg2.connect(
        host=c.host, port=c.port,
        user=c.login, password=c.password,
        dbname=c.schema,
    )


@dag(
    dag_id="weather_etl",
    start_date=datetime(2026, 12, 1),
    schedule=None,
    catchup=False,
    tags=["hw2"],
)
def weather_etl():
    @task
    def extract_to_stg(**context):
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": 52.52,
            "longitude": 13.41,
            "hourly": "temperature_2m,rain",
            "past_days": 2,
            "forecast_days": 7,
        }
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        payload = r.json()

        batch_id = context["ds"]

        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO stg.weather_raw (batch_id, location, payload)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (batch_id, location) DO NOTHING;
                """, (batch_id, "berlin", json.dumps(payload)))
            conn.commit()

        return batch_id

    @task
    def transform_to_ods(batch_id: str):
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT payload FROM stg.weather_raw
                    WHERE batch_id = %s AND location = 'berlin';
                """, (batch_id,))
                row = cur.fetchone()
                if row is None:
                    raise ValueError(f"batch_id={batch_id} not found in stg.weather_raw")
                payload = row[0]

                hourly = payload["hourly"]
                df = pd.DataFrame({
                    "ts": pd.to_datetime(hourly["time"], utc=True),
                    "temperature_c": hourly["temperature_2m"],
                    "rain_mm": hourly["rain"],
                })
                df["location"] = "berlin"
                df["rain_mm"] = df["rain_mm"].fillna(0.0)
                df = df.dropna(subset=["temperature_c"])
                df = df[["location", "ts", "temperature_c", "rain_mm"]]

                records = list(df.itertuples(index=False, name=None))
                execute_values(cur, """
                    INSERT INTO ods.weather_hourly (location, ts, temperature_c, rain_mm)
                    VALUES %s
                    ON CONFLICT (location, ts) DO UPDATE
                       SET temperature_c = EXCLUDED.temperature_c,
                           rain_mm       = EXCLUDED.rain_mm,
                           loaded_at     = NOW();
                """, records)
            conn.commit()

        print(f"Loaded {len(records)} rows into ods.weather_hourly")

    @task
    def check_quality():
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) FROM ods.weather_hourly WHERE temperature_c IS NULL;")
                nulls = cur.fetchone()[0]
                if nulls > 0:
                    raise ValueError(f"DQ failed: {nulls} NULL temperature_c")

                cur.execute("""
                    SELECT COUNT(*) FROM (
                        SELECT location, ts, COUNT(*) FROM ods.weather_hourly
                        GROUP BY 1,2 HAVING COUNT(*) > 1
                    ) t;
                """)
                dups = cur.fetchone()[0]
                if dups > 0:
                    raise ValueError(f"DQ failed: {dups} duplicate (location, ts)")

        print("DQ OK")

    batch_id = extract_to_stg()
    transform_to_ods(batch_id) >> check_quality()


weather_etl()