import os
import json
from datetime import datetime

PROGRESS_FILE = "progress_store.json"


def load_progress():
    if not os.path.exists(PROGRESS_FILE):
        return {}

    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return {}


def save_progress(progress_data):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as file:
        json.dump(progress_data, file, ensure_ascii=False, indent=2)


progress_store = load_progress()


def get_user_key(user_id: int) -> str:
    return str(user_id)


def add_progress_entry(user_id: int, entry: dict):
    user_key = get_user_key(user_id)

    if user_key not in progress_store:
        progress_store[user_key] = []

    progress_store[user_key].append(entry)
    save_progress(progress_store)


def build_progress_entry(
    topic: str,
    difficulty: str,
    score: float,
    max_score: int,
    correct_count: int,
    partial_count: int,
    incorrect_count: int
) -> dict:
    return {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "topic": topic,
        "difficulty": difficulty,
        "score": score,
        "max_score": max_score,
        "correct_count": correct_count,
        "partial_count": partial_count,
        "incorrect_count": incorrect_count
    }


def format_progress(user_id: int) -> str:
    user_key = get_user_key(user_id)
    entries = progress_store.get(user_key, [])

    if not entries:
        return "Пока что у тебя нет сохранённых результатов мини-тестов."

    lines = ["Твой прогресс по мини-тестам:\n"]

    recent_entries = entries[-5:]

    for i, entry in enumerate(recent_entries, start=1):
        lines.append(
            f"{i}. {entry['date']}\n"
            f"   Тема: {entry['topic']}\n"
            f"   Сложность: {entry['difficulty']}\n"
            f"   Баллы: {entry['score']} из {entry['max_score']}\n"
            f"   Верно: {entry['correct_count']}, "
            f"частично: {entry['partial_count']}, "
            f"неверно: {entry['incorrect_count']}\n"
        )

    return "\n".join(lines)