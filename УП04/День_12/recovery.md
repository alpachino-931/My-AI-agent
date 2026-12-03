# Резервирование и восстановление

Я описал способ, которым я сам сделал резервную копию и восстанавливал проект на дне 11.

## Что входит в архив

Архив создается из зафиксированной в Git версии через `git archive`. В него входят отслеживаемые файлы папки `УП01/AI-Agent`: код, Dockerfile, `.dockerignore`, compose.yaml, requirements.txt, шаблон `.env.example` и сертификат. Не входят локальный `.env`, ключи, `.venv`, `__pycache__`, логи, история диалогов и сам архив.

## Создание копии

```
ROOT=$(git rev-parse --show-toplevel)
mkdir -p ~/up04-backup
chmod 700 ~/up04-backup
git -C "$ROOT" archive --format=tar.gz -o ~/up04-backup/agent-day11.tar.gz HEAD УП01/AI-Agent
tar -tzf ~/up04-backup/agent-day11.tar.gz
```

Я проверил, что `git ls-files -- .env` ничего не выводит, перед созданием архива.

## Восстановление

```
RESTORE=$(mktemp -d ~/up04-restore.XXXXXX)
tar -xzf ~/up04-backup/agent-day11.tar.gz -C "$RESTORE"
cd "$RESTORE/УП01/AI-Agent"
cp ~/projects/My-AI-agent/УП01/AI-Agent/.env .env
chmod 600 .env
sed -i 's|image: my-ai-agent:1.0|image: my-ai-agent:restore-test|' compose.yaml
sudo docker compose -p up04-restore config --quiet
sudo docker compose -p up04-restore build
sudo docker compose -p up04-restore run --rm agent
```

Так я не затронул исходный проект и основной образ. Для полной изоляции я заменил имя образа только в восстановленной копии. После проверки выполнил `sudo docker compose -p up04-restore down`.

Отдельно о базе знаний: `knowledge_base.db` не входит в архив. Она восстанавливается заново из текстов `knowledge/*.txt` командой `python store.py` или автоматически при первом запуске агента. Это исключает попадание в резервную копию пользовательских данных.
