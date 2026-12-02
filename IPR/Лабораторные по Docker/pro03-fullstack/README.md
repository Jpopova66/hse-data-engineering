# ПРО-3. Web + PostgreSQL + Redis

Три сервиса описаны в docker-compose.yml. Web запускается через Gunicorn и получает пользователей из PostgreSQL, а счётчик увеличивает командой Redis INCR. Только web публикует порт 127.0.0.1:18103. У db и cache есть healthcheck, а web зависит от service_healthy. Пароль подставляется из локального .env, который исключён из Git; для воспроизведения скопируйте .env.example в .env и задайте собственный пароль.

Запуск: `docker compose -p hse-pro03 up -d --build`.

Проверены два запроса до пересоздания: Visits: 1 и Visits: 2; после `docker compose down` и `up -d` получено Visits: 3. Протокол — evidence/before1.html, before2.html, after-recreate.html, ps.txt. Счётчик сохранён, поскольку Redis использует appendonly yes, appendfsync always и именованный том cache-data. PostgreSQL хранит данные в db-data. Обычный down тома не удаляет; down -v удалит данные.

![Страница стека](page.jpg)

Позже в этой изолированной базе для ПРО-4 добавлен пользователь Yulia backup test: он виден на скриншоте. Остальные стенды пользователя не изменялись.
