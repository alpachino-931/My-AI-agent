import json
import math
import re
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "knowledge_base.db"
MODEL = "tf-idf-v1"


def words(text):
    return re.findall(r"\w+", text.lower())


def idf_weights(texts):
    total = len(texts)
    document_frequency = Counter()
    for text in texts:
        document_frequency.update(set(words(text)))
    return {
        word: 1 + math.log((1 + total) / (1 + count))
        for word, count in document_frequency.items()
    }


def vector(text, idf):
    counts = Counter(words(text))
    return {
        word: count * idf.get(word, 0.0)
        for word, count in counts.items()
        if word in idf
    }


def build():
    parts = []
    for path in sorted((ROOT / "knowledge").glob("*.txt")):
        tokens = path.read_text(encoding="utf-8").split()
        for start in range(0, len(tokens), 60):
            text = " ".join(tokens[start:start + 80])
            parts.append((f"{path.name}#{start // 60 + 1}", text))
    if not parts:
        raise ValueError("Нет документов")
    idf = idf_weights([text for _, text in parts])
    rows = [
        (source, text, json.dumps(vector(text, idf), ensure_ascii=False), MODEL)
        for source, text in parts
    ]
    with sqlite3.connect(str(DB)) as db:
        db.execute(
            "CREATE TABLE IF NOT EXISTS chunks ("
            "id INTEGER PRIMARY KEY, source TEXT NOT NULL UNIQUE, "
            "content TEXT NOT NULL, embedding TEXT NOT NULL, "
            "model TEXT NOT NULL)"
        )
        db.execute("DELETE FROM chunks")
        db.executemany(
            "INSERT INTO chunks (source, content, embedding, model) VALUES (?, ?, ?, ?)",
            rows,
        )
    return len(rows)


def ensure_db():
    if not DB.exists():
        build()
        return
    with sqlite3.connect(str(DB)) as db:
        count = db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    if count == 0:
        build()


def cosine(left, right):
    norm = math.sqrt(
        sum(value * value for value in left.values())
        * sum(value * value for value in right.values())
    )
    if norm == 0:
        return 0.0
    return sum(value * right.get(word, 0.0) for word, value in left.items()) / norm


def search(question, k=3):
    ensure_db()
    with sqlite3.connect(str(DB)) as db:
        rows = db.execute(
            "SELECT source, content, embedding FROM chunks WHERE model=?",
            (MODEL,),
        ).fetchall()
    if not rows:
        return []
    idf = idf_weights([content for _, content, _ in rows])
    query = vector(question, idf)
    hits = [
        (cosine(query, json.loads(embedding)), source, content)
        for source, content, embedding in rows
    ]
    return sorted(
        [hit for hit in hits if hit[0] > 0],
        key=lambda hit: hit[0],
        reverse=True,
    )[:k]


if __name__ == "__main__":
    total = build()
    print("Записано фрагментов:", total)
    for score, source, text in search(input("Вопрос: ")):
        print(round(score, 3), source, text[:120])
