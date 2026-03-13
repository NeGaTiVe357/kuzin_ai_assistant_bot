from config import bot, TOPIC_NAME, MAX_QUIZ_QUESTIONS
from keyboards import (
    get_main_keyboard,
    get_quiz_keyboard,
    get_difficulty_keyboard,
    get_self_test_keyboard
)
from memory import ensure_user_history, clear_user_history, get_memory_summary
from ai_utils import get_ai_response
from study_modes import (
    generate_study_mode_response,
    generate_self_test_pack,
    format_questions,
    format_answers
)
from progress import format_progress
from topic_validator import validate_medical_topic
from quiz import (
    quiz_states,
    create_empty_quiz_state,
    evaluate_quiz_answer,
    format_quiz_result,
    add_score,
    send_new_quiz_question,
    finish_quiz_by_logic
)
from logger_utils import write_log

study_mode_states = {}
self_test_states = {}


@bot.message_handler(commands=["start"])
def start_message(message):
    user_id = message.from_user.id
    ensure_user_history(user_id)
    write_log("START", user_id)

    text = (
        f"Привет! Я {TOPIC_NAME}.\n\n"
        "Я могу:\n"
        "• объяснять медицинские термины простыми словами\n"
        "• делать краткие конспекты\n"
        "• давать вопросы для самопроверки\n"
        "• помогать повторять материал перед экзаменом\n"
        "• проводить мини-тест в формате вопрос → ответ → проверка\n"
        "• сохранять результаты тестов\n"
        "• помнить часть диалога\n\n"
        "Важно: я учебный ассистент и не заменяю врача.\n\n"
        "Выбери кнопку или просто напиши вопрос."
    )

    bot.send_message(message.chat.id, text, reply_markup=get_main_keyboard())


@bot.message_handler(commands=["help"])
def help_message(message):
    write_log("HELP", message.from_user.id)

    text = (
        "Что я умею:\n\n"
        "📘 Объяснить термин — объясню медицинский термин просто\n"
        "📚 Краткий конспект — сделаю короткий конспект по теме\n"
        "❓ Вопросы для самопроверки — составлю вопросы и по кнопке покажу ответы\n"
        "🧠 Повторение перед экзаменом — помогу быстро повторить тему\n"
        "📝 Мини-тест — проведу тест в формате вопрос → твой ответ → моя проверка\n"
        "📊 Мой прогресс — покажу последние результаты мини-тестов\n"
        "🧠 Что ты помнишь? — покажу краткую память последних сообщений\n"
        "🧹 Очистить память — удалю историю диалога\n\n"
        "Команды:\n"
        "/start — приветствие\n"
        "/help — помощь\n"
        "/clear — очистить память"
    )

    bot.send_message(message.chat.id, text, reply_markup=get_main_keyboard())


@bot.message_handler(commands=["clear"])
def clear_history_command(message):
    user_id = message.from_user.id
    clear_user_history(user_id)
    quiz_states.pop(user_id, None)
    study_mode_states.pop(user_id, None)
    self_test_states.pop(user_id, None)
    write_log("CLEAR", user_id)

    bot.send_message(
        message.chat.id,
        "Память диалога очищена. Начинаем заново.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "🧹 Очистить память")
def clear_history_button(message):
    user_id = message.from_user.id
    clear_user_history(user_id)
    quiz_states.pop(user_id, None)
    study_mode_states.pop(user_id, None)
    self_test_states.pop(user_id, None)
    write_log("CLEAR_BUTTON", user_id)

    bot.send_message(
        message.chat.id,
        "Я очистил память диалога.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "🧠 Что ты помнишь?")
def show_memory(message):
    user_id = message.from_user.id
    ensure_user_history(user_id)
    write_log("SHOW_MEMORY", user_id)
    memory_text = get_memory_summary(user_id)

    bot.send_message(message.chat.id, memory_text, reply_markup=get_main_keyboard())


@bot.message_handler(func=lambda message: message.text == "📊 Мой прогресс")
def show_progress(message):
    user_id = message.from_user.id
    write_log("SHOW_PROGRESS", user_id)
    progress_text = format_progress(user_id)

    bot.send_message(
        message.chat.id,
        progress_text,
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "📘 Объяснить термин")
def explain_term_button(message):
    write_log("EXPLAIN_TERM_BUTTON", message.from_user.id)

    bot.send_message(
        message.chat.id,
        "Напиши медицинский термин, и я объясню его простыми словами.\n\nНапример: анемия, тахикардия, гипоксия.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "📚 Краткий конспект")
def summary_mode_button(message):
    user_id = message.from_user.id
    study_mode_states[user_id] = "summary"
    write_log("SUMMARY_MODE", user_id)

    bot.send_message(
        message.chat.id,
        "Напиши тему, и я сделаю краткий конспект.\n\nНапример: анемия, гипоксия, воспаление.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "❓ Вопросы для самопроверки")
def self_test_mode_button(message):
    user_id = message.from_user.id
    self_test_states[user_id] = {"mode": "waiting_for_topic"}
    write_log("SELF_TEST_MODE", user_id)

    bot.send_message(
        message.chat.id,
        "Напиши тему, и я составлю вопросы для самопроверки.\n\nНапример: сердечная недостаточность, дыхательная система.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "✅ Показать ответы")
def show_self_test_answers(message):
    user_id = message.from_user.id

    if user_id not in self_test_states or self_test_states[user_id].get("mode") != "ready":
        bot.send_message(
            message.chat.id,
            "Сначала запроси вопросы для самопроверки.",
            reply_markup=get_main_keyboard()
        )
        return

    state = self_test_states[user_id]
    write_log("SELF_TEST_SHOW_ANSWERS", user_id, f"topic={state['topic']}")
    text = format_answers(state["topic"], state["questions"], state["answers"])

    bot.send_message(
        message.chat.id,
        text,
        reply_markup=get_self_test_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "🔁 Новый список вопросов")
def new_self_test_questions(message):
    user_id = message.from_user.id

    if user_id not in self_test_states:
        bot.send_message(
            message.chat.id,
            "Сначала выбери режим самопроверки.",
            reply_markup=get_main_keyboard()
        )
        return

    self_test_states[user_id] = {"mode": "waiting_for_topic"}
    write_log("SELF_TEST_NEW_LIST", user_id)

    bot.send_message(
        message.chat.id,
        "Напиши новую тему для самопроверки.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "⛔ Завершить режим")
def finish_self_test_mode(message):
    user_id = message.from_user.id
    self_test_states.pop(user_id, None)
    write_log("SELF_TEST_FINISH", user_id)

    bot.send_message(
        message.chat.id,
        "Режим самопроверки завершён.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "🧠 Повторение перед экзаменом")
def exam_review_mode_button(message):
    user_id = message.from_user.id
    study_mode_states[user_id] = "exam_review"
    write_log("EXAM_REVIEW_MODE", user_id)

    bot.send_message(
        message.chat.id,
        "Напиши тему, и я помогу быстро её повторить перед экзаменом.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "📝 Мини-тест")
def mini_test_button(message):
    user_id = message.from_user.id
    quiz_states[user_id] = create_empty_quiz_state()
    write_log("QUIZ_START", user_id)

    bot.send_message(
        message.chat.id,
        "Напиши тему для мини-теста.\n\nНапример: анемия, гипоксия, анатомия сердца.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "🟢 Лёгкий")
def easy_level(message):
    set_difficulty_and_start(message, "easy")


@bot.message_handler(func=lambda message: message.text == "🟡 Средний")
def medium_level(message):
    set_difficulty_and_start(message, "medium")


@bot.message_handler(func=lambda message: message.text == "🔴 Сложный")
def hard_level(message):
    set_difficulty_and_start(message, "hard")


def set_difficulty_and_start(message, difficulty: str):
    user_id = message.from_user.id

    if user_id not in quiz_states or quiz_states[user_id]["mode"] != "waiting_for_difficulty":
        bot.send_message(
            message.chat.id,
            "Сначала выбери тему мини-теста.",
            reply_markup=get_main_keyboard()
        )
        return

    quiz_states[user_id]["difficulty"] = difficulty
    quiz_states[user_id]["question_number"] = 0
    quiz_states[user_id]["asked_questions"] = []
    quiz_states[user_id]["score"] = 0.0
    quiz_states[user_id]["correct_count"] = 0
    quiz_states[user_id]["partial_count"] = 0
    quiz_states[user_id]["incorrect_count"] = 0

    write_log("QUIZ_DIFFICULTY_SET", user_id, f"difficulty={difficulty}")

    bot.send_message(
        message.chat.id,
        f"Выбран уровень сложности. Начинаем мини-тест по теме «{quiz_states[user_id]['topic']}».",
        reply_markup=get_quiz_keyboard()
    )

    send_new_quiz_question(
        bot,
        message.chat.id,
        user_id,
        get_quiz_keyboard(),
        get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "⛔ Отменить тест")
def cancel_quiz(message):
    user_id = message.from_user.id
    quiz_states.pop(user_id, None)
    write_log("QUIZ_CANCEL", user_id)

    bot.send_message(
        message.chat.id,
        "Мини-тест отменён.",
        reply_markup=get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "▶️ Следующий вопрос")
def next_quiz_question(message):
    user_id = message.from_user.id

    if user_id not in quiz_states:
        bot.send_message(
            message.chat.id,
            "Сначала запусти мини-тест.",
            reply_markup=get_main_keyboard()
        )
        return

    state = quiz_states[user_id]

    if state["mode"] != "waiting_for_next_action":
        bot.send_message(
            message.chat.id,
            "Сначала ответь на текущий вопрос.",
            reply_markup=get_quiz_keyboard()
        )
        return

    write_log("QUIZ_NEXT_QUESTION", user_id)

    send_new_quiz_question(
        bot,
        message.chat.id,
        user_id,
        get_quiz_keyboard(),
        get_main_keyboard()
    )


@bot.message_handler(func=lambda message: message.text == "⛔ Завершить тест")
def finish_quiz(message):
    user_id = message.from_user.id
    finish_quiz_by_logic(bot, message.chat.id, user_id, get_main_keyboard())


@bot.message_handler(func=lambda message: message.text == "ℹ️ Помощь")
def help_button(message):
    help_message(message)


@bot.message_handler(content_types=["text"])
def handle_text_message(message):
    user_id = message.from_user.id
    user_text = message.text.strip()

    if not user_text:
        bot.send_message(
            message.chat.id,
            "Пожалуйста, напиши текстовое сообщение.",
            reply_markup=get_main_keyboard()
        )
        return

    if user_id in quiz_states and quiz_states[user_id]["mode"] == "waiting_for_topic":
        validation = validate_medical_topic(user_text)

        if not validation["is_valid"]:
            write_log("INVALID_QUIZ_TOPIC", user_id, f"text={user_text}")
            bot.send_message(
                message.chat.id,
                "Похоже, это не очень похоже на учебную медицинскую тему.\n\n"
                f"Причина: {validation['reason']}\n\n"
                "Попробуй написать что-то вроде:\n"
                "• анемия\n"
                "• гипоксия\n"
                "• анатомия сердца\n"
                "• дыхательная недостаточность",
                reply_markup=get_main_keyboard()
            )
            return

        topic = validation["normalized_topic"]
        quiz_states[user_id]["topic"] = topic
        quiz_states[user_id]["mode"] = "waiting_for_difficulty"
        write_log("QUIZ_TOPIC_VALID", user_id, f"topic={topic}")

        bot.send_message(
            message.chat.id,
            f"Тема мини-теста: «{topic}».\nТеперь выбери уровень сложности.",
            reply_markup=get_difficulty_keyboard()
        )
        return

    if user_id in quiz_states and quiz_states[user_id]["mode"] == "waiting_for_answer":
        state = quiz_states[user_id]

        result_data = evaluate_quiz_answer(
            topic=state["topic"],
            question=state["current_question"],
            reference_answer=state["current_answer"],
            explanation=state["current_explanation"],
            user_answer=user_text
        )

        result_text = format_quiz_result(result_data)
        add_score(user_id, result_data["result"])
        write_log("QUIZ_ANSWER", user_id, f"result={result_data['result']}")

        state["mode"] = "waiting_for_next_action"

        if state["question_number"] >= MAX_QUIZ_QUESTIONS:
            bot.send_message(
                message.chat.id,
                result_text + "\n\nЭто был последний вопрос. Нажми «Завершить тест».",
                reply_markup=get_quiz_keyboard()
            )
        else:
            bot.send_message(
                message.chat.id,
                result_text + "\n\nНажми «Следующий вопрос» или «Завершить тест».",
                reply_markup=get_quiz_keyboard()
            )
        return

    if user_id in quiz_states and quiz_states[user_id]["mode"] == "waiting_for_next_action":
        bot.send_message(
            message.chat.id,
            "Ответ уже проверен. Нажми «Следующий вопрос» или «Завершить тест».",
            reply_markup=get_quiz_keyboard()
        )
        return

    if user_id in self_test_states and self_test_states[user_id].get("mode") == "waiting_for_topic":
        validation = validate_medical_topic(user_text)

        if not validation["is_valid"]:
            write_log("INVALID_SELF_TEST_TOPIC", user_id, f"text={user_text}")
            bot.send_message(
                message.chat.id,
                "Это не похоже на корректную учебную медицинскую тему.\n\n"
                f"Причина: {validation['reason']}\n\n"
                "Попробуй, например:\n"
                "• гипоксия\n"
                "• воспаление\n"
                "• анатомия сердца",
                reply_markup=get_main_keyboard()
            )
            return

        topic = validation["normalized_topic"]

        try:
            bot.send_chat_action(message.chat.id, "typing")
            pack = generate_self_test_pack(topic)
            write_log("SELF_TEST_TOPIC_VALID", user_id, f"topic={topic}")

            self_test_states[user_id] = {
                "mode": "ready",
                "topic": topic,
                "questions": pack["questions"],
                "answers": pack["answers"]
            }

            text = format_questions(topic, pack["questions"])

            bot.send_message(
                message.chat.id,
                text,
                reply_markup=get_self_test_keyboard()
            )
        except Exception as e:
            write_log("ERROR", user_id, f"self_test_generation_error={e}")
            bot.send_message(
                message.chat.id,
                f"Произошла ошибка:\n{e}",
                reply_markup=get_main_keyboard()
            )
        return

    if user_id in study_mode_states:
        selected_mode = study_mode_states.pop(user_id)

        validation = validate_medical_topic(user_text)

        if not validation["is_valid"]:
            write_log("INVALID_STUDY_TOPIC", user_id, f"text={user_text}")
            bot.send_message(
                message.chat.id,
                "Это не похоже на корректную учебную медицинскую тему.\n\n"
                f"Причина: {validation['reason']}\n\n"
                "Попробуй, например:\n"
                "• анемия\n"
                "• гипоксия\n"
                "• анатомия сердца\n"
                "• сердечная недостаточность",
                reply_markup=get_main_keyboard()
            )
            return

        topic = validation["normalized_topic"]

        try:
            bot.send_chat_action(message.chat.id, "typing")
            reply = generate_study_mode_response(selected_mode, topic)
            write_log("STUDY_MODE_TOPIC_VALID", user_id, f"mode={selected_mode}; topic={topic}")

            bot.send_message(
                message.chat.id,
                reply,
                reply_markup=get_main_keyboard()
            )
        except Exception as e:
            write_log("ERROR", user_id, f"study_mode_error={e}")
            bot.send_message(
                message.chat.id,
                f"Произошла ошибка:\n{e}",
                reply_markup=get_main_keyboard()
            )
        return

    try:
        bot.send_chat_action(message.chat.id, "typing")
        reply = get_ai_response(user_id, user_text)

        bot.send_message(
            message.chat.id,
            reply,
            reply_markup=get_main_keyboard()
        )

    except Exception as e:
        write_log("ERROR", user_id, f"general_error={e}")
        bot.send_message(
            message.chat.id,
            f"Произошла ошибка:\n{e}",
            reply_markup=get_main_keyboard()
        )