# Pro1. Retention: сохранить две последние версии

## Задание

Опубликовать версии 1.0.0–1.0.4 и удалить старые, оставив две последние.

## Решение

[cleanup.sh](cleanup.sh) получает список через Storage API, выбирает только каталоги вида X.Y.Z, сортирует `sort -V`, считает число версий и удаляет первые `TOTAL-KEEP` методом DELETE. При числе версий не более двух удалений нет.

Подготовка на отдельном учебном стенде:

```bash
for VERSION in 1.0.0 1.0.1 1.0.2 1.0.3 1.0.4; do
  printf '%s\n' "$VERSION" > pro02-publish/myapp/VERSION
  printf "print('hello %s')\n" "$VERSION" > pro02-publish/myapp/main.py
  bash pro02-publish/publish.sh "$VERSION"
done
bash pro01-cleanup/cleanup.sh
curl -s --user admin "$ART_URL/api/storage/myapp-local/myapp/" | grep uri
```

В фактическом прогоне пять начальных архивов опубликованы подготовительным HTTP-клиентом, затем запущен именно приложенный Bash-скрипт очистки.

## Фактический результат

[Полный журнал](evidence/run.txt), [проверочный ответ Storage API](evidence/after.json):

```text
До: 1.0.0 1.0.1 1.0.2 1.0.3 1.0.4
Удалены: 1.0.0 1.0.1 1.0.2
После: 1.0.3 1.0.4
EXIT_CODE=0
```

Вычисление `head -n "$((TOTAL-KEEP))"` переносимее отрицательного аргумента head. Оставшиеся версии проверены сразу после очистки; последующие задания добавляют новые версии.
