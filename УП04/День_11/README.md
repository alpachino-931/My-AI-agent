# День 11. Резервирование и восстановление агента

Я выполнил работу в виртуальной машине Ubuntu Server, не изменяя исходный проект.

Версия Git: 2.43.0. Версия Docker: 29.1.3. Compose: 2.40.3. Команда `docker compose config --quiet` прошла без ошибок. Проверка `git ls-files -- .env` не вывела ничего, значит секрет не отслеживается Git.

## Резервная копия

Я создал папку `~/up04-backup` с правами 700 и собрал архив из зафиксированной в Git версии:

```
ROOT=$(git rev-parse --show-toplevel)
git -C "$ROOT" archive --format=tar.gz -o ~/up04-backup/agent-day11.tar.gz HEAD УП01/AI-Agent
```

Коммит, с которого сделан архив: `df3a64b`. Имя архива: `agent-day11.tar.gz`, размер около 278 KB. Внутри 470 записей, включая Dockerfile, `.dockerignore`, compose.yaml, requirements.txt, код агента и сертификат. Секретов и истории диалогов в архиве нет. Архив я оставил локально и в GitHub не загружал.

## Восстановление

Я распаковал архив в отдельную папку, созданную через `mktemp`:

```
RESTORE=$(mktemp -d ~/up04-restore.XXXXXX)
tar -xzf ~/up04-backup/agent-day11.tar.gz -C "$RESTORE"
```

Путь восстановления: `/home/luchaev/up04-restore.WhICvh`. Локальный `.env` я скопировал из исходного проекта и ограничил доступ через `chmod 600`. В восстановленной копии заменил имя образа на `my-ai-agent:restore-test`, чтобы не задевать основной тег.

Сборку и запуск я делал с отдельным именем проекта:

```
sudo docker compose -p up04-restore config --quiet
sudo docker compose -p up04-restore build
sudo docker compose -p up04-restore run --rm agent
```

## Испытания

| № | Проверка | Ожидаемый результат | Фактический результат | Статус |
|-|-|-|-|-|
| 1 | Файлы после восстановления | Папка агента и конфигурация на месте | Я увидел все папки дней, Dockerfile, compose.yaml, requirements.txt и `.env` с правами 600 | Пройден |
| 2 | Сборка образа | Compose собирает образ без ошибки | Команда `build` завершилась, образ `my-ai-agent:restore-test` собран | Пройден |
| 3 | Основной запрос | Агент отвечает по базе знаний | На вопрос про `list.append()` получен ответ, источник `python_lists.txt`, `chunk_id=0`, score 0.1480 | Пройден |
| 4 | Повторный запуск | Новый контейнер снова отвечает | Второй запрос про NameError дал ответ, источник `python_errors.txt`, `chunk_id=0`, score 0.3002 | Пройден |

Ошибок при восстановлении не было. После испытаний я выполнил `docker compose -p up04-restore down`, тестовая сеть удалена, исходный проект не поврежден.
