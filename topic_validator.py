import re
import json
from config import client


def basic_topic_check(topic: str) -> tuple[bool, str]:
    topic = topic.strip()

    if len(topic) < 2:
        return False, "Слишком короткая тема."

    if len(topic) > 60:
        return False, "Слишком длинная тема."

    letters = re.findall(r"[A-Za-zА-Яа-яЁё]", topic)
    if len(letters) < 2:
        return False, "В теме слишком мало букв."

    # Если только бессмысленный набор латинских символов без пробелов
    if re.fullmatch(r"[A-Za-z]{4,}", topic) and topic.lower() not in {
        "heart", "brain", "liver", "lung", "blood"
    }:
        return False, "Похоже на случайный набор латинских букв."

    # Если много странных символов
    strange_chars = re.findall(r"[^A-Za-zА-Яа-яЁё0-9\s\-]", topic)
    if len(strange_chars) > 2:
        return False, "В теме слишком много посторонних символов."

    return True, ""


def validate_medical_topic(topic: str) -> dict:
    """
    Возвращает:
    {
      "is_valid": True/False,
      "normalized_topic": "...",
      "reason": "..."
    }
    """
    is_ok, reason = basic_topic_check(topic)
    if not is_ok:
        return {
            "is_valid": False,
            "normalized_topic": topic.strip(),
            "reason": reason
        }

    prompt = f"""
Ты проверяешь тему для учебного Telegram-бота для студентов медицинских вузов.

Тема пользователя:
"{topic}"

Определи:
1. Является ли это реальной учебной медицинской темой, термином, разделом, системой органов, анатомической структурой, заболеванием, синдромом, физиологическим процессом, дисциплиной или близкой темой для студента-медика.
2. Если формулировка нормальная, можно слегка нормализовать её.
3. Если это бессмысленный набор букв, случайный текст или явно не учебная медицинская тема — отклони.

Верни ответ строго в формате JSON:
{{
  "is_valid": true,
  "normalized_topic": "нормализованная тема",
  "reason": "краткая причина"
}}

или

{{
  "is_valid": false,
  "normalized_topic": "исходная тема",
  "reason": "краткая причина отказа"
}}

Не добавляй ничего кроме JSON.
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_completion_tokens=300
        )

        content = completion.choices[0].message.content.strip()
        data = json.loads(content)

        return {
            "is_valid": bool(data.get("is_valid", False)),
            "normalized_topic": str(data.get("normalized_topic", topic.strip())),
            "reason": str(data.get("reason", ""))
        }
    except Exception:
        # если модель не ответила как надо, лучше не блокировать всё подряд
        return {
            "is_valid": True,
            "normalized_topic": topic.strip(),
            "reason": ""
        }