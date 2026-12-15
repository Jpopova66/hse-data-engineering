# ДЗ1. JFrog Artifactory — task1–task15

**Автор:** Попова Юлия Валерьевна  
**Предмет:** Инструменты промышленной разработки, 2026/2027, модули 1–2 (ИПР)  
**Уровень:** базовый, задания 1–15.  
**Проверка и оформление:** 15.12.2026.

## Итог

Для всех 15 заданий найдены и проверены опубликованные подтверждения выполнения от 18.11.2026. Стенд и сетевые задания повторно 15 декабря не запускались: ниже приведены исторические результаты, а не новый прогон сервиса. Подготовленные для повторения скрипты отдельно прошли офлайн-проверку синтаксиса; обе версии приложения запущены, архивы собраны и просмотрены — [журнал](offline-checks.txt). Копии скриншотов в `evidence/` идентичны исходным Git-блобам; их SHA указаны в [реестре](audit.json).

[Условия преподавателя](https://github.com/vladoky/artifactory-lab-students) · [Файл для сдачи](ДЗ1_Попова_ссылка.txt) · [Проверка полноты](AUDIT.md)

| Задание | Что выполнено | Подтверждение |
|---|---|---|
| 1 | Запуск стенда | [Результат](evidence/task01.png) |
| 2 | Проверка готовности | [Результат](evidence/task02-ui.png) |
| 3 | Вход и смена пароля | [Результат](evidence/task03-onboarding.png) |
| 4 | Создание репозитория в UI | [Результат](evidence/task04.png) |
| 5 | Список репозиториев через API | [Результат](evidence/task05.png) |
| 6 | Приложение и архив | [Результат](evidence/task06.txt) |
| 7 | Публикация 1.0.0 | [Результат](evidence/task07.png) |
| 8 | Артефакт в UI | [Результат](evidence/task08.png) |
| 9 | Скачивание | [Результат](evidence/task09.png) |
| 10 | Проверка SHA-256 | [Результат](evidence/task10.txt) |
| 11 | Версия 1.0.1 | [Результат](evidence/task11.png) |
| 12 | Паспорт файла | [Результат](evidence/task12.png) |
| 13 | Конвейер sha256 | [Результат](evidence/task13.txt) |
| 14 | Проверка суммы при загрузке | [Результат](evidence/task14.png) |
| 15 | Поиск AQL | [Результат](evidence/task15.png) |

## Как читать результаты

- Скриншоты показывают реальные ответы Docker, Artifactory UI и REST API. Текстовые файлы сохраняют вывод архива, совпавшие суммы и конвейер.
- В заданиях 3–4 интерфейс переведён браузером на русский. Точное имя `myapp-local` и тип `Generic` подтверждаются JSON API в задании 5.
- Команды ниже предназначены для Bash (Linux/WSL/Git Bash). В PowerShell используйте `curl.exe`, чтобы не вызвать псевдоним другого инструмента.
- `curl --user admin` запрашивает пароль интерактивно. Пароли, токены и ключи в этот каталог не включены.

## Задание 1. Запуск стенда

Выполнена команда `docker compose up -d`, затем:

```bash
docker compose ps
```

В [выводе](evidence/task01.png) оба контейнера `artifactory` и `artifactory-postgres` имеют статус `Up 7 minutes (healthy)`. API доступен на 8081, UI — на 8082. PostgreSQL хранит данные приложения; параметры соединения задаются переменными `JF_SHARED_DATABASE_*` в compose-файле преподавателя.

## Задание 2. Готовность сервиса

```bash
curl -i http://localhost:8082/router/api/v1/system/health
curl -o /dev/null -w '%{http_code}\n' http://localhost:8082/ui/
```

[Health](evidence/task02-health.png) вернул `HTTP/1.1 200 OK`, `state: HEALTHY`, `message: OK`. [Проверка UI](evidence/task02-ui.png) показывает `UI HTTP 200`. Запущенный контейнер и готовое приложение — разные состояния; проверен именно ответ сервиса.

## Задание 3. Вход и смена пароля

Выполнен вход в UI под `admin`, задан новый пароль и завершён мастер настройки. [Смена пароля](evidence/task03-password.png), [завершение мастера](evidence/task03-onboarding.png), [основной экран после входа](evidence/task04.png). Пароль на скриншоте скрыт.

## Задание 4. Local Generic-репозиторий

В Administration → Repositories создан `myapp-local` типа Local / Generic. [Список в UI](evidence/task04.png); исходное латинское имя видно в [ответе API](evidence/task05.png). Local хранит загруженные мной артефакты, Generic позволяет хранить обычные файлы и архивы.

## Задание 5. Список репозиториев

```bash
curl --fail --silent --show-error --user admin \
  http://localhost:8081/artifactory/api/repositories
```

В [реальном ответе](evidence/task05.png) есть объект:

```json
{"key":"myapp-local","description":"","type":"LOCAL",
 "url":"http://localhost:8081/artifactory/myapp-local","packageType":"Generic"}
```

## Задание 6. Приложение и архив

```bash
mkdir -p myapp
printf "%s\n" "print('hello from myapp')" > myapp/main.py
printf '1.0.0\n' > myapp/VERSION
tar -czf myapp-1.0.0.tar.gz -C myapp .
tar -tzf myapp-1.0.0.tar.gz
```

[Сохранённый вывод](evidence/task06.txt):

```text
./
./main.py
./VERSION
```

Исходники для повторной сборки находятся в `app/`, скрипт — [build.sh](scripts/build.sh). Новая сборка может иметь другую SHA-256 из-за метаданных tar/gzip; исторические суммы ниже относятся к архивам на скриншотах.

## Задание 7. Публикация

```bash
curl --fail-with-body --silent --show-error --user admin \
  -T myapp-1.0.0.tar.gz \
  http://localhost:8081/artifactory/myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz
```

[Ответ сервера](evidence/task07.png) содержит:

```text
repo: myapp-local
path: /myapp/1.0.0/myapp-1.0.0.tar.gz
size: 200
sha256: a425a40a35eca30e4fb7d2e8ae6ab4a23d6d3606d7e4b4f76e11a0d8bfe3f58e
```

Создание: `2026-11-18T16:54:06.510Z`, загрузил `admin`. Готовый вариант скрипта: [upload.sh](scripts/upload.sh).

## Задание 8. Артефакт в интерфейсе

В дереве раскрыт путь `myapp-local → myapp → 1.0.0 → myapp-1.0.0.tar.gz`. На [скриншоте](evidence/task08.png) видны размер 200 bytes, пользователь admin и контрольные суммы. Полное значение SHA-256, сокращённое по ширине панели UI, сохранено в заданиях 7, 10 и 12.

## Задание 9. Скачивание

```bash
curl --fail --user admin -O \
  http://localhost:8081/artifactory/myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz
ls -la myapp-1.0.0.tar.gz
```

В исходном [скриншоте PowerShell](evidence/task09.png) использован аналог `Get-Item ... | Format-Table Name, Length`: файл `myapp-1.0.0.tar.gz`, длина **200 байт**. Для публикации используется PUT, для скачивания — GET.

## Задание 10. Целостность

[Сохранённая проверка](evidence/task10.txt):

```text
Скачанный файл:  a425a40a35eca30e4fb7d2e8ae6ab4a23d6d3606d7e4b4f76e11a0d8bfe3f58e
Artifactory API: a425a40a35eca30e4fb7d2e8ae6ab4a23d6d3606d7e4b4f76e11a0d8bfe3f58e
Результат: суммы совпадают.
```

Это подтверждает совпадение скачанного файла с опубликованным. Проверка выполняется командой `shasum -a 256 myapp-1.0.0.tar.gz` (в Linux также `sha256sum`). Совпадение хешей — требуемый результат для отчёта. Отдельный скриншот эксперимента с порчей файла в исходной папке не опубликован; он не выдаётся здесь за выполненный.

## Задание 11. Новая версия

Изменены `main.py` и `VERSION`, собран и загружен архив 1.0.1. [Дерево UI](evidence/task11.png) содержит **две папки: 1.0.0 и 1.0.1**.

В ответе сервера задания 14 сохранена сумма содержимого архива 1.0.1:

```text
1.0.0: a425a40a35eca30e4fb7d2e8ae6ab4a23d6d3606d7e4b4f76e11a0d8bfe3f58e
1.0.1: 9051604cb85c4a63f1968fe988cdb6cb365761e219912325a9976ca27627f2c0
```

Суммы различаются, размер второго архива — 219 байт. Публикация новой версии не затирает старую.

## Задание 12. Паспорт артефакта

```bash
curl --fail --silent --show-error --user admin \
  http://localhost:8081/artifactory/api/storage/myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz
curl --fail --silent --show-error --user admin \
  http://localhost:8081/artifactory/api/storage/myapp-local/myapp/
```

[JSON файла и папки](evidence/task12.png) показывает `size: "200"`, `createdBy: "admin"`, время создания, `downloadUri`, SHA-1, MD5, SHA-256. В `children` папки присутствуют `/1.0.0` и `/1.0.1`.

## Задание 13. Конвейер

[Сохранённая строка и результат](evidence/task13.txt):

```bash
curl --fail --silent --show-error --user admin \
  'http://localhost:8081/artifactory/api/storage/myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz' \
  | grep '"sha256"' | cut -d'"' -f4 | sort -u
```

Результат — `a425a40a35eca30e4fb7d2e8ae6ab4a23d6d3606d7e4b4f76e11a0d8bfe3f58e`. `grep` выбирает строки sha256, `cut` извлекает значение, `sort -u` убирает повтор одной суммы из checksums/originalChecksums. Для произвольного JSON надёжнее `jq -r '.checksums.sha256'`. [info.sh](scripts/info.sh) содержит готовый вариант.

## Задание 14. Проверка суммы на приёме

[На одном скриншоте](evidence/task14.png) зафиксированы оба опыта:

| Переданная сумма | Ответ | Результат |
|---|---|---|
| Верная SHA-256 архива 1.0.1 | HTTP 201 | Файл принят в `myapp/1.0.1-checked/` |
| `0000` | HTTP 409 | `Checksum policy ... rejected the artifact`; запрос отклонён |

Важная деталь: в исходном опыте оба PUT направлялись по одному адресу. После успешной загрузки файл **уже существует**. Последующий отказ 409 не удаляет ранее принятый файл; сохранённая сумма осталась верной, что видно в последней команде скриншота. Поэтому фразу из инструкции «файл не появился» нельзя применять к этому уже занятому пути. Для отдельной проверки отсутствия новой ошибочной загрузки следует выбрать новый путь. Скрипт [checked-upload.sh](scripts/checked-upload.sh) использует для плохой суммы отдельный суффикс `-bad`; это подготовленный вариант повторения, не новый опубликованный прогон.

## Задание 15. AQL

Первый запрос ищет все архивы приложения:

```aql
items.find({"repo":"myapp-local","name":{"$match":"myapp*"}})
```

Итоговый запрос только для 1.0.0:

```aql
items.find({"repo":"myapp-local","type":"file","path":{"$match":"myapp/1.0.0*"}})
```

```bash
curl --fail --silent --show-error --user admin -X POST \
  -H 'Content-Type: text/plain' --data-binary @queries/version-1.0.0.aql \
  http://localhost:8081/artifactory/api/search/aql
```

[Реальный ответ](evidence/task15.png): первый поиск вернул 3 артефакта (1.0.0, 1.0.1, 1.0.1-checked); второй — **ровно один**, `myapp/1.0.0/myapp-1.0.0.tar.gz`, размер 200, `range.total: 1`.

## Вывод

Выполнена базовая работа с менеджером артефактов: запуск и проверка сервиса, настройка репозитория, публикация двух версий, скачивание, сравнение хешей, запрос метаданных, контроль загрузки и AQL-поиск. Для сдачи ДЗ1 собраны результаты task1–task15; задания повышенного уровня к этой работе не относятся.
