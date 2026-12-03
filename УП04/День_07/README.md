# День 7. Подготовка и сборка образа агента

Я проверил готовность виртуальной машины перед сборкой. Docker 29.1.3 установлен, служба active (running), hello-world ранее запускался успешно. Репозиторий находится в `~/projects/My-AI-agent`, агент - в `УП01/AI-Agent`.

## Версии Python

В Ubuntu Server я получил Python 3.12.3 командой `python3 --version`. В собранном образе я проверил версию командой `sudo docker run --rm --entrypoint python my-ai-agent:1.0 --version`, она показала Python 3.12.14. Базовый образ `python:3.12-slim` подошел.

## Что я написал в Dockerfile

```
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "Итоговый агент/agent.py"]
```

`FROM` задает базу с Python. `WORKDIR` создает рабочую папку `/app`. `ENV` включает вывод без задержки. Первый `COPY` переносит список зависимостей, `RUN` их устанавливает. Второй `COPY` переносит код проекта с учетом `.dockerignore`. В `CMD` я указал фактическую точку входа моего агента, а не `main.py`, потому что мой запуск находится в папке `Итоговый агент`.

## Что я исключил через .dockerignore

```
.venv/
venv/
.env
.env.*
!.env.example
.git/
__pycache__/
*.pyc
*.log
chat_history.txt
*.pem
*.key
```

Я проверил командой `git check-ignore .env`, что `.env` действительно игнорируется. Сертификат с расширением `.crt` остался в контексте сборки,потому что он нужен для доступа к GigaChat.

## Сборка

Я выполнил команду из папки агента:

```
sudo docker build -t my-ai-agent:1.0 .
```

Сборка завершилась успешно, всего было 7 шагов. Команда `sudo docker images my-ai-agent` показала образ `my-ai-agent` с тегом `1.0`, идентификатор `0f6c314d00f0`, размер около 315 MB на диске.
