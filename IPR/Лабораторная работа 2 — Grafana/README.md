# Лабораторная работа 2 — Grafana

Выполнила: **Юлия Попова (Jpopova66)**. Проверено 9 декабря 2026 года.

**[Отчёт: выполнение всех 10 заданий, ответы и скриншоты](REPORT.md).**

Исходные задания: [vladoky/monitoring-lab-students, lab2-grafana](https://github.com/vladoky/monitoring-lab-students/tree/main/lab2-grafana).

## Запуск

Требуются Docker Compose и Python 3 (для дополнительных проверок).

1. Скопировать эту папку целиком. Перейти в неё.
2. Скопировать `.env.example` в `.env`, заменить четыре значения своими локальными паролями.
3. Выполнить:

```bash
docker compose up -d
docker compose ps
```

После готовности баз Grafana доступна по [http://localhost:3001](http://localhost:3001). Пользователь `admin`, пароль из `.env`. Prometheus — [http://localhost:9091](http://localhost:9091). Эти порты отличаются от исходных, чтобы не мешать лабораторной 1.

Источники, пять дашбордов и NodeDown создаются автоматически через provisioning. Через 1–2 минуты появятся значения rate CPU. Для пользователя Viewer:

```bash
python scripts/setup_access.py
```

Логин `ivan`, пароль `VIEWER_PASSWORD` из локального `.env`. Дополнительно:

```bash
python scripts/load_and_annotate.py
python scripts/snapshot.py
```

Первый скрипт создаёт две аннотации и короткую CPU-нагрузку в отдельном одноразовом контейнере. Второй создаёт локальный снапшот с данными и печатает ссылку. Снапшот не публикуется на внешнем сервисе.

## Что хранится в репозитории

- `compose.yaml`, `config/` — воспроизводимый стенд.
- `provisioning/` — три источника, провайдеры дашбордов, правило NodeDown.
- `dashboards/` — пять JSON-дашбордов для автоматической загрузки.
- `exports/` — итоговые экспорты, включая снапшот с фиксированными данными.
- `community/` — оригинальные JSON сообщества для сравнения с адаптациями.
- `init.sql`, `mysql-init.sql` — данные магазина и доставки.
- `evidence/` — настоящие скриншоты и результаты API-проверок выполнения.
- `scripts/` — вспомогательные скрипты без сохранённых паролей.

Для контролируемого теста NodeDown: `docker compose stop node-exporter`, дождаться Pending → Firing, затем обязательно `docker compose start node-exporter`.

Остановка с сохранением данных: `docker compose down`. Флаг `-v` удаляет тома и их данные. Пароли, сеансовые cookies и ключ удаления снапшота в Git не включены.

