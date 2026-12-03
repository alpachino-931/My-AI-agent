# Инструкция эксплуатации

Я записал порядок действий, по которому сам получал и запускал агента. Все команды выполняются в Ubuntu Server, если не указано иное.

## 1. Получение проекта

В папке `~/projects` я выполнил:

```
git clone https://github.com/alpachino-931/My-AI-agent.git
cd My-AI-agent/УП01/AI-Agent
```

Ожидаемый результат: папка агента с файлами `Dockerfile`, `compose.yaml`, `requirements.txt`.

## 2. Проверка Docker

```
docker --version
sudo systemctl status docker --no-pager
sudo docker compose version
```

Ожидаемый результат: версии 29.1.3 и 2.40.3, служба active (running).

## 3. Локальная конфигурация

```
cp .env.example .env
chmod 600 .env
```

Затем я заполнил `.env` своими значениями. Ожидаемый результат: файл доступен только владельцу, в репозиторий не попадает.

## 4. Сборка и запуск

```
sudo docker compose config --quiet
sudo docker compose build
sudo docker compose run --rm agent
```

Ожидаемый результат: проверка конфигурации проходит, образ `my-ai-agent:1.0` собирается, агент загружает 13 чанков и ждет вопрос. В неинтерактивном терминале я добавляю `-T`.

## 5. Завершение и пересборка

Для выхода из агента я ввожу `выход`. После работы выполняю:

```
sudo docker compose down
```

Если изменился код, Dockerfile или зависимости, я делаю `sudo docker compose build` перед новым запуском. Если изменился только `.env`, достаточно нового запуска. Массовую очистку Docker не применяю.
