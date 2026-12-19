1. Проектирование аналитического результата

1.1 Потребитель - аналитик или синоптик, который следит за погодой и готовит сводки
Вопросы, на которые отвечает витрина:
- какая средняя температура по дням за последние 9 дней и как онаменяется?
- сколько часов с дождем в каждмо дне и какая сумма осадков?

1.2 Гранулярность: "Одна строка = один день х одна локация" 
Ключ: (location, date)
Измерения:

| Измерение | Тип | Описание |
|---|---|---|
| location | TEXT | Локация |
| date | DATE | день |

Показатели:


| Показатель | Формула | Единица |
|---|---|---|
| avg_temperature_c | AVG(temperature_c) по 24 часам | C |
| min_temperature_c | MIN(temperature_c) | C |
| max_temperature_c | MAX(temperature_c) | C |
| temperature_amplitude_c | MAX(temperature_c) - MIN(temperature_c) |C |
| total_rain_mm | SUM(rain_mm) | мм |
| rain_hours | COUNT(*) FILTER (WHERE rain_mm > 0) | часов |
| hours_in_day | COUNT(*) | часов |


Фильтры включения
- location = 'berlin' — единственная локация в текущей выборке
- только дни, где hours_in_day = 24, т.е. полные сутки
Фильтры исключения:
- дни с hours_in_day < 24 — неполные дни
- строки с temperature_c IS NULL — уже отфильтрованы, но дополнительнопроверяются

1.3 Fact-таблица dm.weather_daily с измерениями location и date.
Физическое представление
dm.weather_daily, потому что:
- BI-инструменты (Metabase) работают с таблицами быстрее и стабильнее;
- можно явно показать загрузку/обновление строк;
- для view пришлось бы показывать только CREATE VIEW + запрос, чтоменее наглядно для демонстрации обновления.
Способ обновления
При каждом запуске. Для 9 дней это дешево и гарантирует идемпотентность: повторный запуск на том же входе даёт те же строки и показатели, без дублей.

2.1 
DROP TABLE IF EXISTS + CREATE TABLE AS: это полный пересчёт, который гарантирует идемпотентность — повторный запуск даёт тот же результат, без дублей
Альтернатива для идемпотентности без DROP: TRUNCATE dm.weather_daily; INSERT INTO ... SELECT ... — тоже работает, но DROP + CREATE проще и надёжнее 

Команды построения

docker compose exec -T target_postgres psql -U etl_user -d etl_db < sql/dm_weather_daily.sql

Показ строк, ключей и результата запроса
# строки
docker compose exec target_postgres psql -U etl_user -d etl_db \ -c "SELECT * FROM dm.weather_daily ORDER BY date LIMIT 10;"

# ключ
docker compose exec target_postgres psql -U etl_user -d etl_db \ -c "\d dm.weather_daily"

# результат запроса
docker compose exec target_postgres psql -U etl_user -d etl_db \ -c "SELECT date, avg_temperature_c, total_rain_mm, rain_hours FROM dm.weather_daily ORDER BY date;"

# способ обновления
Первый запуск
docker compose exec -T target_postgres psql -U etl_user -d etl_db < sql/dm_weather_daily.sql
docker compose exec target_postgres psql -U etl_user -d etl_db -c "SELECT COUNT(*) FROM dm.weather_daily;"

Второй запуск
docker compose exec -T target_postgres psql -U etl_user -d etl_db < sql/dm_weather_daily.sql
docker compose exec target_postgres psql -U etl_user -d etl_db -c "SELECT COUNT(*) FROM dm.weather_daily;"


# поднять metabase в docker
docker compose up -d metabase


не успел я остальное :((((

