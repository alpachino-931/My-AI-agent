import logging
import os
import sys
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from gigachat import GigaChat
from gigachat.models import ChatMessage

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
RAG_DIR = PROJECT_DIR / "19 Эмбеддинги"
CERT_PATH = PROJECT_DIR / "15 Ошибки и Pydantic" / "certs" / "russian_trusted_root_ca_pem (1).crt"
LOG_FILE = BASE_DIR / "agent.log"

MAX_PAIRS = 3

sys.path.insert(0, str(PROJECT_DIR))
sys.path.insert(0, str(RAG_DIR))
from tools import run_agent

file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler],
    force=True,
)
logging.getLogger("httpx").setLevel(logging.WARNING)

SYSTEM_MESSAGE = "Ты помощник по поиску ошибок в коде на Python."


def trim_history(history: List[ChatMessage], max_pairs: int = MAX_PAIRS) -> List[ChatMessage]:
    system = history[0]
    dialogue = history[1:]
    return [system] + dialogue[-max_pairs * 2:]


def show_history(history: List[ChatMessage]) -> None:
    print(f"Сообщений в истории: {len(history)}")
    for number, message in enumerate(history):
        content = message.content
        if isinstance(content, list):
            content = content[0].text if content else ""
        preview = str(content).replace("\n", " ")[:60]
        print(f"  {number}. {message.role}: {preview}")


def main() -> None:
    logging.info("Старт итогового агента")

    load_dotenv(PROJECT_DIR / ".env")
    key = os.getenv("GIGACHAT_CREDENTIALS")
    scope = os.getenv("GIGACHAT_SCOPE")
    if not key:
        logging.error("Не найден GIGACHAT_CREDENTIALS")
        print("Не найден ключ API. Проверьте файл .env рядом с .env.example в папке AI-Agent.")
        sys.exit(1)

    print("Итоговый ИИ-агент: поиск ошибок в коде.")
    print("Вопрос ищется в базе знаний, затем GigaChat объясняет ответ.")
    print("Команды: выход | очистить | история\n")

    messages = [ChatMessage(role="system", content=SYSTEM_MESSAGE)]

    with GigaChat(
        credentials=key,
        scope=scope,
        model="GigaChat-2",
        ca_bundle_file=str(CERT_PATH),
        timeout=60,
    ) as client:
        while True:
            try:
                raw = input("Вы: ")
            except (EOFError, KeyboardInterrupt):
                print("\nДиалог завершен.")
                break

            user_text = raw.strip()
            command = user_text.lower()

            if command in ("выход", "exit", "quit"):
                print("Диалог завершен.")
                break

            if not user_text:
                logging.warning("Получен пустой ввод")
                print("Запрос пустой. Введите вопрос по Python.")
                continue

            if command == "очистить":
                messages = messages[:1]
                print("История диалога очищена. Системная инструкция сохранена.")
                continue

            if command == "история":
                show_history(messages)
                continue

            try:
                tool, answer, sources = run_agent(client, user_text)
            except Exception as error:
                logging.error("Сбой: %s", type(error).__name__)
                print("Ошибка запроса. Проверьте настройки и сеть.")
                continue

            print("Инструмент:", tool)
            print(answer)
            print("Источники:", sources)

            messages.append(ChatMessage(role="user", content=user_text))
            messages.append(ChatMessage(role="assistant", content=answer))
            messages = trim_history(messages)
            logging.info("Успех: %s", tool)

    print("Журнал событий: agent.log")


if __name__ == "__main__":
    main()
