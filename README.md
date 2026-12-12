
## Задача
Обернуть ДЗ1 в Apache Airflow: разложить выполнение на задачи, управлять зависимостями,
спроектировать слои STG/ODS, реализовать инкрементальную загрузку и обеспечить
корректный повторный запуск без дублей.

## Связь с ДЗ1
Логика перенесена из ДЗ1. Источник (Open-Meteo) и целевая таблица те же

## Источник
- **Тип:** REST API, без ключа.
- **Endpoint:** `https://api.open-meteo.com/v1/forecast`
- **Параметры:** `latitude=52.52`, `longitude=13.41`, `hourly=temperature_2m,rain`, `past_days=2`, `forecast_days=7`.
- **Данные:** почасовая температура и сумма дождя для Берлина.
- **Объём:** получилось 216 строк (9 дней по 24 часа) за один запуск.
- **Ссылка:** https://open-meteo.com/en/docs

### Слой STG

| Свойство | Значение |
|---|---|
| Назначение | Сырой JSON-ответ API без обработки |
| Таблица | `stg.weather_raw` |
| Поля | `batch_id` TEXT, `location` TEXT, `payload` JSONB, `loaded_at` TIMESTAMPTZ |
| Ключ | `(batch_id, location)` |
| Гранулярность | 1 пакет = 1 запуск DAG |

### Слой ODS

| Свойство | Значение |
|---|---|
| Назначение | Очищенные и типизированные данные, готовые к анализу |
| Таблица | `ods.weather_hourly` |
| Поля | `location` TEXT, `ts` TIMESTAMPTZ, `temperature_c` NUMERIC(6,3), `rain_mm` NUMERIC(6,3), `loaded_at` TIMESTAMPTZ |
| Ключ | `(location, ts)` |
| Гранулярность | 1 час на 1 локацию |

## Запуск
docker compose up airflow-init
docker compose up -d
docker compose ps


Успешный запуск
![Успешный запуск](image1.png)

Повторный запуск
![Повторный запуск](image-1.png)

Идемпотентность и отсутствие дублей
![Идемпотентность и отсутствие дублей](image2.png)

Инкремент в STG
![Инкремент в STG](image-2.png)

Падение после добавления строки с NULL в temperature_c
![Падение после добавления строки с NULL в temperature_c](image-3.png)

В процессе настройки пайплайна и проверки работы Airflow я случайно выполнил команду airflow dags delete weather_etl --yes и очистил историю запусков. Потом заново запустил DAG дважды для демонстрации корректной работы с manual_repeat_1 и manual_repeat_4.