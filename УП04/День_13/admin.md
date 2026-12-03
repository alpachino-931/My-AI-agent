# Руководство администратора

Я описал проверенный порядок развертывания агента. Все команды выполняются в Ubuntu Server, рабочая папка указана перед каждым блоком.

## 1. Получение проекта

Рабочая папка: `~/projects`.

```
git clone https://github.com/alpachino-931/My-AI-agent.git
cd My-AI-agent/УП01/AI-Agent
```

Ожидаемый результат: папка агента с файлами `Dockerfile`, `.dockerignore`, `compose.yaml`, `requirements.txt`.

## 2. Проверка Docker и Compose

Рабочая папка: `~/projects/My-AI-agent/УП01/AI-Agent`.

```
docker --version
sudo systemctl status docker --no-pager
sudo docker compose version
sudo docker compose config --quiet
sudo docker compose config --services
```

Я получил Docker 29.1.3, Compose 2.40.3, службу active (running), проверку конфигурации без ошибок и имя сервиса `agent`.

## 3. Локальная конфигурация

Рабочая папка: та же.

```
cp .env.example .env
chmod 600 .env
```

Заполняются только переменные `GIGACHAT_CREDENTIALS` и `GIGACHAT_SCOPE`. Значения я не привожу. Сертификат находится в `15 Ошибки и Pydantic/certs/russian_trusted_root_ca_pem (1).crt` и копируется в образ через `COPY . .`.

## 4. Сборка и запуск

```
sudo docker compose build
sudo docker compose run --rm agent
sudo docker compose ps -a
```

Ожидаемый результат: образ `my-ai-agent:1.0` собран, агент загружает 13 чанков и ждет вопрос, после выхода контейнер с `--rm` удаляется.

## 5. Остановка, повторный запуск и восстановление

Остановка и удаление сети проекта:

```
sudo docker compose down
sudo docker compose ps -a
```

Не применяю `down -v`. Повторный запуск делается той же командой `run --rm agent`. Резервирование и восстановление я описал в [День_12/recovery.md](../День_12/recovery.md).

В Git не входят `.env`, ключи, `.venv`, `__pycache__`, логи, база `knowledge_base.db` и архивы. Их получают локально: `.env` - от владельца ключа по шаблону, остальное создается заново при сборке.

База знаний не требует отдельного переноса: `store.py` создает таблицу и заполняет ее из `knowledge/*.txt` при первом запуске. Проверить это можно командой `python store.py`, а внутри образа - `docker compose run --rm --entrypoint python agent store.py`.
