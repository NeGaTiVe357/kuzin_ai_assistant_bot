import os
import json
from config import MEMORY_FILE, MAX_HISTORY_MESSAGES, SYSTEM_PROMPT


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except Exception:
        return {}


def save_memory(memory_data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as file:
        json.dump(memory_data, file, ensure_ascii=False, indent=2)


user_histories = load_memory()


def get_user_key(user_id: int) -> str:
    return str(user_id)


def get_base_history():
    return [{"role": "system", "content": SYSTEM_PROMPT}]


def ensure_user_history(user_id: int):
    user_key = get_user_key(user_id)
    if user_key not in user_histories:
        user_histories[user_key] = get_base_history()
        save_memory(user_histories)


def clear_user_history(user_id: int):
    user_key = get_user_key(user_id)
    user_histories[user_key] = get_base_history()
    save_memory(user_histories)


def trim_history(user_id: int):
    user_key = get_user_key(user_id)
    history = user_histories[user_key]

    if len(history) > MAX_HISTORY_MESSAGES:
        system_message = history[0]
        recent_messages = history[-(MAX_HISTORY_MESSAGES - 1):]
        user_histories[user_key] = [system_message] + recent_messages
        save_memory(user_histories)


def remember_message(user_id: int, role: str, content: str):
    user_key = get_user_key(user_id)
    user_histories[user_key].append({
        "role": role,
        "content": content
    })
    trim_history(user_id)
    save_memory(user_histories)


def get_memory_summary(user_id: int) -> str:
    user_key = get_user_key(user_id)
    history = user_histories.get(user_key, get_base_history())

    if len(history) <= 1:
        return "Сейчас память почти пустая. Я помню только свою роль: помощник для студентов медицинских вузов."

    visible_messages = history[1:]
    lines = []

    for i, item in enumerate(visible_messages[-6:], start=1):
        role = "Пользователь" if item["role"] == "user" else "Бот"
        text = item["content"].replace("\n", " ")
        if len(text) > 100:
            text = text[:100] + "..."
        lines.append(f"{i}. {role}: {text}")

    return "Вот что я помню из последних сообщений:\n\n" + "\n".join(lines)