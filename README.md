# AI-Practice

Учебный проект: ИИ-агент для поиска и исправления ошибок в Python. Агент ищет похожие фрагменты в локальной базе знаний, дополняет вопрос найденным контекстом и получает ответ от GigaChat. Ответ печатается вместе со списком источников.

## Структура

- `УП01/AI-Agent` - код агента, база знаний, зависимости и документация по запуску.
- `УП04/День_01` и `УП04/День_02` - отчеты по Ubuntu Server.
- `УП04/День_03` ... `УП04/День_14` - инвентаризация, приемка, развертывание, Docker, Compose, восстановление и эксплуатационная документация.

## Состав агента

Точка входа: `УП01/AI-Agent/Итоговый агент/agent.py`.

Модель: GigaChat-2, внешний API Сбера. Библиотеки: gigachat, python-dotenv, numpy.

База знаний: тексты в `УП01/AI-Agent/knowledge`, таблица SQLite `knowledge_base.db` с весами TF-IDF. База создается автоматически при первом запуске, если файла нет. Повторно ее можно заполнить командой `python store.py`.

Поиск: `store.py` считает сходство вопроса с фрагментами. `rag.py` передает три лучших фрагмента в модель. `tools.py` выбирает инструмент: поиск по базе или подсчет слов.

## Запуск на хосте

Нужен Python 3.8 или новее. Проверено на Python 3.8.13 и 3.12.14.

Linux:

```
cd УП01/AI-Agent
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python "Итоговый агент/agent.py"
```

Windows:

```
cd УП01\AI-Agent
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
.venv\Scripts\python.exe "Итоговый агент/agent.py"
```

Заполните `.env` локально:

```
GIGACHAT_CREDENTIALS=ваш_ключ_в_base64
GIGACHAT_SCOPE=GIGACHAT_API_PERS
```

Ключ получают в кабинете Сбера: кодируют пару client_id и client_secret в base64. Переменные пишут в разные строки. Файл `.env` не публикуется.

После запуска агент загружает базу и ждет вопрос. Примеры:

```
Что делает list.append()?
Как исправить NameError?
Сколько слов в фразе "раз два три"?
```

Команды: `выход`, `очистить`, `история`.

## Запуск через Docker

В папке `УП01/AI-Agent`:

```
sudo docker compose config --quiet
sudo docker compose build
sudo docker compose run --rm agent
sudo docker compose down
```

Образ `my-ai-agent:1.0` собирается из `Dockerfile`. Файл `.dockerignore` исключает `.env`, `.venv`, логи и базу. Переменные передаются через локальный `.env` параметром `env_file`, сам файл в образ не копируется. В неинтерактивном терминале добавьте `-T` к `docker compose run`.

База внутри контейнера создается автоматически из текстов в `knowledge`. Если нужно пересоздать ее вручную:

```
sudo docker compose run --rm --entrypoint python agent store.py
```

## Проверка базы знаний

```
cd УП01/AI-Agent
python store.py
python -c "import sqlite3; print(sqlite3.connect('knowledge_base.db').execute('SELECT COUNT(*) FROM chunks').fetchone()[0])"
```

Ожидается 9 фрагментов и модель `tf-idf-v1`.

## Безопасность

В репозитории нет `.env`, ключей и базы с данными. `.gitignore` и `.dockerignore` исключают эти файлы. Если ключ когда-либо был опубликован, его нужно отозвать у поставщика.

Подробные отчеты по дням практики находятся в `УП04`.
