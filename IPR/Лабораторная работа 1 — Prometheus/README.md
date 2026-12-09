# Лабораторная работа 1 — Prometheus

Юлия Попова, Jpopova66.

Решения всех 10 заданий из [monitoring-lab-students/lab1-prometheus](https://github.com/vladoky/monitoring-lab-students/tree/main/lab1-prometheus).

## Что сдавать

Откройте **[REPORT.md](REPORT.md)**: там ответы на вопросы, результаты запросов и скриншоты.
[Папка evidence](evidence) содержит исходные ответы HTTP API и журналы экспериментов.
Готовые запросы — [queries.promql](queries.promql).

## Запуск готового стенда

1. Скопируйте .env.example в .env и задайте собственные локальные пароли.
2. Из этой папки выполните:

~~~bash
docker compose up -d --build
docker compose ps
~~~

3. Откройте:
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3000 — пользователь admin, пароль из .env
   - Приложение: http://localhost:5001
   - Метрики приложения: http://localhost:5001/metrics
   - Alertmanager: http://localhost:9093

Grafana автоматически получает источник http://prometheus:9090 и панель «Запросы приложения в секунду». Импортировать её вручную не требуется.

Финальный конфиг Prometheus использует опрос каждые 5 секунд, хранение 7 дней и именованный том prometheus-data.
Все опубликованные порты привязаны к 127.0.0.1.

## Состав стенда

- Prometheus 3.8.0.
- node_exporter 1.13.1 — CPU, память, файловые системы Linux-среды Docker Desktop.
- Flask-приложение со счётчиком app_requests_total.
- PostgreSQL 16, база shop и postgres_exporter 0.17.1.
- blackbox_exporter 0.27.0 — HTTP-проверки.
- Alertmanager 0.29.0 — приём алерта NodeDown.
- Grafana 13.3 — график запросов в секунду.

На Windows Docker Desktop node_exporter видит Linux-среду Docker, а не физическую систему Windows. Для метрики корневой overlay-файловой системы в compose явно разрешён этот тип ФС. Это адаптация учебного стенда; значения диска относятся к этой файловой системе.

## Повторить основные проверки

~~~bash
docker compose exec db psql -U postgres -d shop -c "SELECT count(*),sum(amount) FROM order_items;"
curl -X POST http://localhost:9090/-/reload
docker compose stop node-exporter
~~~

Через время опроса и for: 20s алерт NodeDown перейдёт в firing. Проверьте Alerts и Alertmanager. После проверки восстановите exporter:

~~~bash
docker compose start node-exporter
~~~

Для нагрузки приложения можно выполнить:

~~~bash
python scripts/load_app.py
~~~

## Хранение

Обычная остановка: docker compose down. Тома и история сохраняются.

В папке storage-test находится **отдельный одноразовый стенд** для проверки down -v. Он использует порт 19090 и отдельный проект hse-prom-storage-test. Его историю намеренно удаляют, не затрагивая основной стенд:

~~~bash
docker compose -p hse-prom-storage-test -f storage-test/compose.yaml up -d
docker compose -p hse-prom-storage-test -f storage-test/compose.yaml down -v
~~~

Не выполняйте down -v для основного проекта, если его история нужна.

В first-run лежит заполненный минимальный конфиг первого задания (после изменения интервала на 5s).
Полный рабочий конфиг всех последующих заданий находится в config.

