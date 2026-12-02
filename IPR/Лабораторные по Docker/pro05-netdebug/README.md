# ПРО-5. Расследование сетевого сбоя

Использован собственный стек ПРО-3, чтобы не ломать другие лабораторные. Отключён только hse-pro03-db-1: `docker network disconnect hse-pro03_default hse-pro03-db-1`.

| Симптом / шаг | Команда | Наблюдение и вывод |
|---|---|---|
| Страница перестала отвечать нормально | HTTP-запрос localhost:18103 | Запрос превысил тайм-аут 5 секунд: web не может подключиться к базе, см. evidence/http-broken.txt |
| Контейнеры не завершились | docker ps --filter name=hse-pro03 | Процессы работают: это не падение контейнеров |
| Проверка состава сети | docker network inspect hse-pro03_default | Web и cache подключены, db отсутствует, см. network-broken.json |
| DNS из web | docker exec hse-pro03-web-1 getent hosts db | Нет адреса, ненулевой exit code в dns-broken.txt |
| Состояние самой базы | docker logs hse-pro03-db-1 --tail 8 | PostgreSQL готов принимать подключения, проблема вне процесса базы |
| Ремонт | docker network connect --alias db hse-pro03_default hse-pro03-db-1 | Вернулось имя сервиса db |
| Проверка ремонта | getent hosts db и HTTP-запрос | DNS вернул IP, страница снова показала пользователей и счётчик |

Файлы ids-before.txt и ids-after.txt подтверждают одинаковые ID контейнеров: стек не пересоздавался.

Причина: db был отсоединён от общей сети Docker, из-за чего web потерял DNS-имя и сетевой доступ к базе.
