import json
from config import client, MAX_QUIZ_QUESTIONS
from progress import add_progress_entry, build_progress_entry
from logger_utils import write_log

quiz_states = {}


def create_empty_quiz_state():
    return {
        "mode": "waiting_for_topic",
        "topic": None,
        "difficulty": None,
        "question_number": 0,
        "current_question": None,
        "current_answer": None,
        "current_explanation": None,
        "asked_questions": [],
        "score": 0.0,
        "correct_count": 0,
        "partial_count": 0,
        "incorrect_count": 0
    }


def get_difficulty_prompt(difficulty: str) -> str:
    if difficulty == "easy":
        return "Вопрос должен быть базовым и простым, на знание определения, факта или базовой функции."
    if difficulty == "medium":
        return "Вопрос должен быть среднего уровня сложности, на понимание темы, сравнение или объяснение."
    if difficulty == "hard":
        return "Вопрос должен быть сложным, требовать рассуждения, связи между понятиями или клинической логики на учебном уровне."
    return "Вопрос должен быть понятным студенту."


def generate_quiz_question(topic: str, difficulty: str, asked_questions: list[str]) -> dict:
    asked_block = "\n".join([f"- {q}" for q in asked_questions]) if asked_questions else "нет"
    difficulty_prompt = get_difficulty_prompt(difficulty)

    prompt = f"""
Ты помощник для студентов медицинских вузов.
Составь ОДИН новый вопрос для мини-теста по теме: "{topic}".

Сложность:
{difficulty_prompt}

Уже использованные вопросы:
{asked_block}

Нельзя повторять или перефразировать уже использованные вопросы.

Верни ответ строго в формате JSON:
{{
  "question": "текст вопроса",
  "answer": "краткий эталонный ответ",
  "explanation": "краткое пояснение"
}}

Требования:
- вопрос должен соответствовать выбранной сложности;
- вопрос должен быть понятным и конкретным;
- ответ должен быть коротким;
- пояснение должно быть коротким и полезным;
- не добавляй ничего кроме JSON.
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_completion_tokens=500
    )

    content = completion.choices[0].message.content.strip()

    try:
        data = json.loads(content)
        write_log("QUIZ_QUESTION_GENERATED", details=f"topic={topic}; difficulty={difficulty}")
        return {
            "question": data.get("question", "Не удалось создать вопрос."),
            "answer": data.get("answer", ""),
            "explanation": data.get("explanation", "")
        }
    except Exception:
        write_log("QUIZ_QUESTION_ERROR", details=f"topic={topic}; difficulty={difficulty}")
        return {
            "question": "Не удалось корректно создать вопрос. Попробуй нажать «Следующий вопрос» ещё раз.",
            "answer": "",
            "explanation": ""
        }


def evaluate_quiz_answer(topic: str, question: str, reference_answer: str, explanation: str, user_answer: str) -> dict:
    prompt = f"""
Ты проверяешь ответ студента медицинского вуза.

Тема: {topic}
Вопрос: {question}
Эталонный ответ: {reference_answer}
Пояснение: {explanation}
Ответ студента: {user_answer}

Оцени ответ мягко и учебно.

Верни ответ строго в формате JSON:
{{
  "result": "верно" или "частично верно" или "неверно",
  "comment": "краткий комментарий",
  "correct_answer": "краткий правильный ответ"
}}

Не добавляй ничего кроме JSON.
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_completion_tokens=400
    )

    content = completion.choices[0].message.content.strip()

    try:
        data = json.loads(content)
        return {
            "result": data.get("result", "неверно"),
            "comment": data.get("comment", "Не удалось оценить ответ."),
            "correct_answer": data.get("correct_answer", reference_answer or "Нет данных")
        }
    except Exception:
        return {
            "result": "неверно",
            "comment": "Не удалось корректно оценить ответ.",
            "correct_answer": reference_answer or "Нет данных"
        }


def format_quiz_result(result_data: dict) -> str:
    return (
        f"Результат: {result_data['result']}\n"
        f"Комментарий: {result_data['comment']}\n"
        f"Правильный ответ: {result_data['correct_answer']}"
    )


def add_score(user_id: int, result_text: str):
    if user_id not in quiz_states:
        return

    result_text = result_text.lower()
    state = quiz_states[user_id]

    if "частично верно" in result_text:
        state["score"] += 0.5
        state["partial_count"] += 1
    elif "верно" in result_text and "неверно" not in result_text:
        state["score"] += 1.0
        state["correct_count"] += 1
    else:
        state["incorrect_count"] += 1


def difficulty_to_text(difficulty: str) -> str:
    mapping = {
        "easy": "лёгкий",
        "medium": "средний",
        "hard": "сложный"
    }
    return mapping.get(difficulty, "не указан")


def generate_recommendation(state: dict) -> str:
    score = state.get("score", 0.0)
    max_score = MAX_QUIZ_QUESTIONS
    ratio = score / max_score if max_score else 0

    if ratio >= 0.9:
        return "Очень хороший результат. Ты уверенно владеешь темой."
    if ratio >= 0.7:
        return "Хороший результат. База усвоена, но некоторые детали стоит повторить."
    if ratio >= 0.5:
        return "Неплохой результат, но полезно ещё раз пройтись по ключевым определениям и связям между понятиями."
    return "Тему стоит повторить более внимательно: начни с базовых определений, признаков и основных механизмов."


def send_new_quiz_question(bot, chat_id: int, user_id: int, quiz_keyboard, main_keyboard):
    if user_id not in quiz_states:
        bot.send_message(chat_id, "Активного теста нет.", reply_markup=main_keyboard)
        return

    state = quiz_states[user_id]

    if state["question_number"] >= MAX_QUIZ_QUESTIONS:
        finish_quiz_by_logic(bot, chat_id, user_id, main_keyboard)
        return

    state["question_number"] += 1

    quiz_data = generate_quiz_question(
        topic=state["topic"],
        difficulty=state["difficulty"],
        asked_questions=state["asked_questions"]
    )

    state["mode"] = "waiting_for_answer"
    state["current_question"] = quiz_data["question"]
    state["current_answer"] = quiz_data["answer"]
    state["current_explanation"] = quiz_data["explanation"]
    state["asked_questions"].append(quiz_data["question"])

    bot.send_message(
        chat_id,
        f"Вопрос {state['question_number']} из {MAX_QUIZ_QUESTIONS} по теме «{state['topic']}» "
        f"(уровень: {difficulty_to_text(state['difficulty'])}):\n\n"
        f"{quiz_data['question']}\n\n"
        f"Напиши свой ответ.",
        reply_markup=quiz_keyboard
    )


def finish_quiz_by_logic(bot, chat_id: int, user_id: int, main_keyboard):
    if user_id not in quiz_states:
        bot.send_message(chat_id, "Сейчас у тебя нет активного мини-теста.", reply_markup=main_keyboard)
        return

    state = quiz_states[user_id]
    topic = state.get("topic") or "не выбрана"
    difficulty_text = difficulty_to_text(state.get("difficulty"))
    count = state.get("question_number", 0)
    score = state.get("score", 0.0)
    correct_count = state.get("correct_count", 0)
    partial_count = state.get("partial_count", 0)
    incorrect_count = state.get("incorrect_count", 0)
    recommendation = generate_recommendation(state)

    progress_entry = build_progress_entry(
        topic=topic,
        difficulty=difficulty_text,
        score=score,
        max_score=MAX_QUIZ_QUESTIONS,
        correct_count=correct_count,
        partial_count=partial_count,
        incorrect_count=incorrect_count
    )
    add_progress_entry(user_id, progress_entry)

    write_log(
        "QUIZ_FINISHED",
        user_id,
        f"topic={topic}; difficulty={difficulty_text}; score={score}/{MAX_QUIZ_QUESTIONS}"
    )

    quiz_states.pop(user_id, None)

    bot.send_message(
        chat_id,
        f"Мини-тест завершён.\n"
        f"Тема: {topic}\n"
        f"Сложность: {difficulty_text}\n"
        f"Пройдено вопросов: {count}\n"
        f"Баллы: {score} из {MAX_QUIZ_QUESTIONS}\n"
        f"Верно: {correct_count}\n"
        f"Частично верно: {partial_count}\n"
        f"Неверно: {incorrect_count}\n\n"
        f"Рекомендация: {recommendation}",
        reply_markup=main_keyboard
    )