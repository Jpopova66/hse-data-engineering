# ПРО-10. Сборка и публикация в GitHub Actions

Приложение и workflow опубликованы в отдельном репозитории: https://github.com/Jpopova66/hse-docker-pro-ci.

Workflow .github/workflows/docker.yml запускается при push в main и вручную. Он получает код, собирает образ, поднимает изолированные PostgreSQL/Redis/web, проверяет HTTP-ответ на Alice, Bob, Charlie и Visits, входит в Docker Hub через секреты и публикует образ с тегом полного SHA коммита.

Секреты репозитория: DOCKERHUB_USERNAME и DOCKERHUB_TOKEN. Токен должен иметь права Read & Write; его значение не хранится в коде или отчёте. Пользователь добавляет токен непосредственно в GitHub Settings → Secrets and variables → Actions.

Локальная проверка после зелёного CI:

```bash
docker pull juliapo66/hse-docker-pro-ci:COMMIT_SHA
cp .env.example .env
# В .env задать свой DB_PASSWORD и WEB_IMAGE с реальным COMMIT_SHA
docker compose -p hse-pro10 up -d
curl http://localhost:18111
docker compose -p hse-pro10 down
```

Compose использует image, без build. Проверка выполнена 2 декабря 2026 года. [Прогон 46934605617](https://github.com/Jpopova66/hse-docker-pro-ci/actions/runs/46934605617) завершился success: Build, Smoke test, Login to Docker Hub и Push commit tag успешны.

Проверенный тег: `juliapo66/hse-docker-pro-ci:37c2860f6d991600a95ebbcfdf6e35e272e19597`.

Digest: `sha256:08de00601c8381bf108b836c4ea7be911bc0208b9ac955ed711ab5ceda334db1`.

Образ скачан командой docker pull и запущен через `docker compose -p hse-pro10 up -d --no-build` с WEB_PORT=18111. HTTP-запрос вернул Alice, Bob, Charlie и Visits: 1. PostgreSQL и Redis имеют статус healthy. Доказательства в evidence: ci-run.json, pull.txt, digest.txt, ps.txt и http.html. После проверки выполнен down без удаления томов.

Тег latest изменяемый: в разные моменты он может означать разные сборки, что мешает повторению развёртывания и откату. Тег по SHA связывает образ с определённым состоянием кода; для строгой неизменности развёртывание дополнительно фиксируют по digest, поскольку даже SHA-тег технически можно перезаписать в реестре без специальных правил.
