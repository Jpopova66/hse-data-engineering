# Лабораторная работа 3 — Apache Superset

Выполнила: Юлия Попова, GitHub: Jpopova66.

Источник заданий: [vladoky/monitoring-lab-students, lab3-superset](https://github.com/vladoky/monitoring-lab-students/tree/main/lab3-superset).
Работа выполнена на отдельном стенде Superset 5.0.0 + PostgreSQL 16 + MySQL 8.0.
Локальный адрес: http://localhost:8089. Порт отличается от методички, чтобы не затрагивать прежнюю установку Superset.

Графики и наборы данных созданы воспроизводимым скриптом через модели самого Superset. Запросы, отображение графиков, фильтры, SQL Lab и вход viewer проверены в работающем веб-интерфейсе. Скриншоты ниже сняты с настоящего Superset.

## Что находится в папке

- [REPORT.md](REPORT.md) — ответы на все 10 заданий и результаты.
- [compose.yaml](compose.yaml), [Dockerfile](Dockerfile), [superset_config.py](superset_config.py) — готовый стенд.
- [init.sql](init.sql), [mysql-init.sql](mysql-init.sql) — исходные учебные данные.
- [queries.sql](queries.sql) — запросы SQL Lab и независимые проверки.
- [scripts/bootstrap.py](scripts/bootstrap.py) — создание подключений, трёх dataset, 11 графиков и дашборда.
- [evidence/dashboard-export.zip](evidence/dashboard-export.zip) — штатный экспорт дашборда; пароли подключений заменены на XXXXXXXX.
- [evidence](evidence) — скриншоты, SQL-результаты, проверки импорта, прав и сохранности данных.

## Запуск

Команды выполняются из этой папки. Docker Desktop должен работать.

1. Скопируйте .env.example в .env и задайте собственные пароли и длинный случайный SUPERSET_SECRET_KEY. Файл .env не публикуется.
2. Выполните:

~~~bash
docker compose up -d --build
docker compose exec superset superset db upgrade
docker compose exec superset bash -c 'superset fab create-admin --username admin --firstname Admin --lastname Admin --email admin@example.com --password "$ADMIN_PASSWORD"'
docker compose exec superset superset init
docker compose exec superset python /app/lab-scripts/bootstrap.py
docker compose exec superset superset init
~~~

3. Откройте http://localhost:8089 и войдите с заданным локально паролем admin.
4. Откройте http://localhost:8089/superset/dashboard/shop-sales-lab3/ .

Учебный администратор создаётся один раз. При повторном запуске не нужно повторять create-admin.
При восстановлении через ZIP вместо bootstrap используйте Dashboards → Import, укажите пароли обеих баз. Экспорт не содержит сами данные магазина: сначала должны быть подняты PostgreSQL и MySQL.

Для остановки: docker compose down. Не добавляйте -v, если нужно сохранить данные.

## Особенности воспроизведения

Исходный PostgreSQL-генератор дополнен setseed(0.42), чтобы получить воспроизводимый набор. В исходном состоянии 1464 заказа (183 дня × 8), выручка 47 346 630. В задании 9 добавлено ещё 50 заказов за 9 декабря: итог 1514 заказов и 48 719 540. Поэтому на поздних скриншотах сумма отличается от ранних. Полные снимки данных после эксперимента сохранены в evidence/snapshot-postgres.sql и evidence/snapshot-mysql.sql.

Данные MySQL генерируются случайно. Для точного повторения результатов отчёта используйте сохранённый дамп; при новом запуске числа по районам могут отличаться.

