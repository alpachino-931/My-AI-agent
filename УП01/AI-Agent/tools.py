import json
import math

from rag import ask, rag_answer


def word_count(text):
    return len(text.split())


def run_agent(client, question):
    rules = (
        'Выбери инструмент. Если пользователь просит посчитать количество слов '
        'и передает фразу, верни {"tool":"word_count","text":"фраза"} с текстом '
        'пользователя. Иначе верни {"tool":"search"}. Только JSON без Markdown.'
    )
    raw = ask(client, rules, question).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()
    call = json.loads(raw)
    if not isinstance(call, dict):
        raise ValueError("Ожидался объект JSON")
    if call.get("tool") == "search":
        answer, sources = rag_answer(client, question)
        return "search", answer, sources
    if call.get("tool") == "word_count":
        text = call.get("text")
        if not isinstance(text, str) or not text or len(text) > 1000:
            raise ValueError("Некорректный текст")
        return "word_count", str(word_count(text)), []
    raise ValueError("Неизвестный инструмент")
