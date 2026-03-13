import json
from config import client
from logger_utils import write_log


def generate_study_mode_response(mode: str, topic: str) -> str:
    if mode == "summary":
        prompt = f"""
Ты помощник для студентов медицинских вузов.

Сделай краткий учебный конспект по теме: "{topic}".

Формат ответа:
1. Краткое определение
2. Основные пункты
3. Что важно запомнить

Пиши просто, понятно и структурированно.
Не делай ответ слишком длинным.
"""
    elif mode == "exam_review":
        prompt = f"""
Ты помощник для студентов медицинских вузов.

Сделай формат быстрого повторения перед экзаменом по теме: "{topic}".

Формат ответа:
1. О чем тема
2. Самое важное
3. Что часто путают
4. Что обязательно запомнить

Ответ должен быть коротким, четким и полезным для повторения.
"""
    else:
        prompt = f"""
Объясни тему "{topic}" для студента медицинского вуза просто и понятно.
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_completion_tokens=800
    )

    write_log("STUDY_MODE_RESPONSE", details=f"mode={mode}; topic={topic}")
    return completion.choices[0].message.content.strip()


def generate_self_test_pack(topic: str) -> dict:
    prompt = f"""
Ты помощник для студентов медицинских вузов.

Составь материал для самопроверки по теме: "{topic}".

Верни ответ строго в формате JSON:
{{
  "questions": [
    "вопрос 1",
    "вопрос 2",
    "вопрос 3",
    "вопрос 4",
    "вопрос 5"
  ],
  "answers": [
    "краткий ответ 1",
    "краткий ответ 2",
    "краткий ответ 3",
    "краткий ответ 4",
    "краткий ответ 5"
  ]
}}

Требования:
- 5 вопросов;
- от простого к более сложному;
- ответы краткие, учебные и понятные;
- не добавляй ничего кроме JSON.
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_completion_tokens=1200
    )

    content = completion.choices[0].message.content.strip()

    try:
        data = json.loads(content)
        questions = data.get("questions", [])
        answers = data.get("answers", [])

        if len(questions) != 5 or len(answers) != 5:
            raise ValueError("Неверный формат данных")

        write_log("SELF_TEST_PACK", details=f"topic={topic}")
        return {
            "questions": questions,
            "answers": answers
        }
    except Exception:
        write_log("SELF_TEST_PACK_ERROR", details=f"topic={topic}")
        return {
            "questions": [
                "Не удалось корректно сгенерировать вопросы."
            ],
            "answers": [
                "Попробуй запросить самопроверку ещё раз."
            ]
        }


def format_questions(topic: str, questions: list[str]) -> str:
    lines = [f"Вот вопросы для самопроверки по теме «{topic}»:\n"]
    for i, question in enumerate(questions, start=1):
        lines.append(f"{i}. {question}")
    lines.append("\nНажми «✅ Показать ответы», если хочешь проверить себя.")
    return "\n".join(lines)


def format_answers(topic: str, questions: list[str], answers: list[str]) -> str:
    lines = [f"Вот ответы для самопроверки по теме «{topic}»:\n"]
    for i, (question, answer) in enumerate(zip(questions, answers), start=1):
        lines.append(f"{i}. Вопрос: {question}")
        lines.append(f"   Ответ: {answer}\n")
    return "\n".join(lines)