# Pro4. Минимальные права пользователя

## Настройка

Через OSS UI создан постоянный пользователь `developer`, email `dev@example.com`, без групп, без прав администратора. Создано разрешение `myapp-dev` только на `myapp-local`:

| Право | Выбрано |
|---|---|
| Read | Да |
| Deploy/Cache | Да |
| Annotate | Нет |
| Delete/Overwrite | Нет |
| Manage | Нет |

[Скриншот сохранённого разрешения](evidence/permissions.png), [модель разрешения](evidence/permission.json), [описание настройки](evidence/setup.txt).

**Отличие от инструкции:** вместо пароля используется пользовательский access token на 15 минут, наследующий эти права. Парольный вход и UI для developer отключены. Это не административный токен и не отдельная учётная запись с расширенными правами.

## Проверка

```bash
printf 'test\n' > test.txt
curl -H "Authorization: Bearer $DEV_TOKEN" -T test.txt \
  -w '\nHTTP: %{http_code}\n' \
  "$ART_URL/myapp-local/developer-test/test.txt"
curl -H "Authorization: Bearer $DEV_TOKEN" -X DELETE \
  -w '\nHTTP: %{http_code}\n' \
  "$ART_URL/myapp-local/developer-test/test.txt"
```

Токен задаётся локально и в Git не сохраняется. В фактическом прогоне те же PUT/DELETE/GET выполнены клиентом Python.

## Фактический результат

[Журнал](evidence/checks.txt):

- PUT под developer: **201**.
- DELETE под developer: **403**.
- GET после запрещённого удаления: **200**, файл остался.
- Удаление тестовой папки под admin: **204**.

## Ответ

CI-пользователю не дают удалять, чтобы ошибка сборки или утечка его токена не позволяла стереть опубликованные версии. Ему достаточно публиковать новые артефакты и читать нужные зависимости; удаление и retention выполняются отдельной ролью.
