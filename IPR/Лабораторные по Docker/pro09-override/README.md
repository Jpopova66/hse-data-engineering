# ПРО-9. Dev и prod через Compose override

Общая база docker-compose.yml описывает сервисы, зависимости, сеть и хранилища. Автоматический docker-compose.override.yml добавляет dev build, bind mount app.py, Flask debug/reloader и порт 18109. docker-compose.prod.yml добавляет image из локального registry, restart: always, ограничения CPU/памяти и порт 18110. Build и кодовый bind mount в prod отсутствуют, поскольку prod запускается явным списком файлов без автоматического dev override.

Dev: `docker compose -p hse-pro09 up -d --build`. Без остановки и пересборки app.py изменён с Users and visits на Dev live edit — Yulia; новый заголовок появился в HTTP-ответе. Результаты evidence/dev-before.html и dev-after.html.

Prod: `docker compose -p hse-pro09 -f docker-compose.yml -f docker-compose.prod.yml up -d --pull always`. Образ localhost:5000/hse-pro-web:1 получен из registry, страница вернула Alice, Bob, Charlie и счётчик. Фактический результат — evidence/prod-http.html.

Пароль подставляется из локального .env; .env исключён из Git, опубликован только .env.example. Поскольку compose config подставляет секреты в открытом виде, сохранена только отредактированная копия evidence/prod-config-redacted.json с REDACTED вместо паролей.

Compose читает файлы слева направо: более поздние значения перекрывают ранние. Словари, например environment, объединяются по ключам. Некоторые последовательности объединяются; ports, volumes и другие ресурсы имеют специальные правила уникальности, поэтому не следует рассчитывать, что любой список просто заменится целиком. В этом решении общие файлы не содержат спорных build/ports/bind mount, а каждый режим явно добавляет своё. Все относительные пути разрешаются относительно первого compose-файла. Для prod переданы только база и prod: автоматический override не применяется.
