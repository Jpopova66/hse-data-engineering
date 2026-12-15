# Pro8. Promotion без пересборки

Через UI созданы Generic Local `myapp-dev-local` и `myapp-prod-local`. Архив 1.2.0 загружен в dev, затем скачан и его **те же байты** переданы в prod. Между этими шагами tar или сборка приложения не запускались.

```bash
curl --fail --user admin -T myapp-1.2.0.tar.gz \
  "$ART_URL/myapp-dev-local/myapp/1.2.0/myapp-1.2.0.tar.gz"
curl --fail --user admin -o promo.tar.gz \
  "$ART_URL/myapp-dev-local/myapp/1.2.0/myapp-1.2.0.tar.gz"
curl --fail --user admin -T promo.tar.gz \
  "$ART_URL/myapp-prod-local/myapp/1.2.0/myapp-1.2.0.tar.gz"
sha256sum promo.tar.gz
```

Фактические HTTP-запросы выполнены клиентом Python. [Ответ dev](evidence/dev-upload.json), [ответ prod](evidence/prod-upload.json), [сверка](evidence/checksums.txt):

```text
dev:  161edee80cd815600a45d6b3d1a4c9462959ed9ba213d21ad727caa3ee64201e
prod: 161edee80cd815600a45d6b3d1a4c9462959ed9ba213d21ad727caa3ee64201e
Binary contents identical: PASS
```

## Почему не пересобирать для prod

При пересборке могут измениться зависимости, базовые образы, инструменты или метаданные упаковки. Тогда в prod попадёт другой артефакт, который не проходил исходные проверки. Promotion переносит уже проверенный файл; совпадение SHA-256 и побайтовое сравнение подтверждают его неизменность.
