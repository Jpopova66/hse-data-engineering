# Лабораторные работы по ИПР

**Юлия Попова · Модуль 2**

| Работа | Дата | Результат и материалы |
| --- | --- | --- |
| Artifactory и REST API | 18.11.2026 | Создан локальный Generic-репозиторий, опубликованы версии приложения, проверена целостность скачанного архива. [Файлы заданий 1–15](https://github.com/Jpopova66/hse-data-engineering/tree/65a38f2a130cc920d8c10f008a99fbf12e5f7b09/IPR/IPR%20Labaratornaya%2018.112026) |
| CI/CD и развёртывание | 25.11.2026 | GitHub Actions проверил код и образ, опубликовал образ в GHCR. Образ скачан через JCR и запущен в Docker Compose. [Репозиторий проекта](https://github.com/Jpopova66/pipeline-lab) |

## Подтверждения по CI/CD

- [Локальный прогон](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/local-checks-answer.md) и [успешные проверки Ruff и pytest в Actions](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/ci-lint-test.md)
- [Сборка Docker-образа](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/docker-build-answer.md) и [проверки Trivy до и после обновления базового образа](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/trivy-scan-answer.md)
- [Публикация в GHCR](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/ghcr-publish-answer.md)
- [Скачивание через Artifactory и кэш](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/artifactory-pull-through-answer.md)
- [Деплой и ответы приложения](https://github.com/Jpopova66/pipeline-lab/blob/main/lesson1/deploy-answer.md)

Запущенное приложение вернуло HTTP 200 на маршрутах `/` и `/health`. В поле `version` главного маршрута указан коммит сборки.
