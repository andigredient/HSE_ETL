DO $$
DECLARE
    dup_count INT;
    null_count INT;
BEGIN
    SELECT COUNT(*) INTO dup_count FROM (
        SELECT location, date, COUNT(*) FROM dm.weather_daily
        GROUP BY 1,2 HAVING COUNT(*) > 1
    ) t;
    IF dup_count > 0 THEN
        RAISE EXCEPTION 'DQ failed: % duplicate (location, date)', dup_count;
    END IF;

    SELECT COUNT(*) INTO null_count FROM dm.weather_daily
    WHERE avg_temperature_c IS NULL OR total_rain_mm IS NULL;
    IF null_count > 0 THEN
        RAISE EXCEPTION 'DQ failed: % NULL metrics', null_count;
    END IF;
END $$;