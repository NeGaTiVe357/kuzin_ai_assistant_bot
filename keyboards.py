from telebot import types


def get_main_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton("🧹 Очистить память"),
        types.KeyboardButton("🧠 Что ты помнишь?")
    )
    keyboard.add(
        types.KeyboardButton("📘 Объяснить термин"),
        types.KeyboardButton("📝 Мини-тест")
    )
    keyboard.add(
        types.KeyboardButton("📚 Краткий конспект"),
        types.KeyboardButton("❓ Вопросы для самопроверки")
    )
    keyboard.add(
        types.KeyboardButton("🧠 Повторение перед экзаменом"),
        types.KeyboardButton("📊 Мой прогресс")
    )
    keyboard.add(types.KeyboardButton("ℹ️ Помощь"))
    return keyboard


def get_quiz_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton("▶️ Следующий вопрос"),
        types.KeyboardButton("⛔ Завершить тест")
    )
    return keyboard


def get_difficulty_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton("🟢 Лёгкий"),
        types.KeyboardButton("🟡 Средний"),
        types.KeyboardButton("🔴 Сложный")
    )
    keyboard.add(types.KeyboardButton("⛔ Отменить тест"))
    return keyboard


def get_self_test_keyboard():
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        types.KeyboardButton("✅ Показать ответы"),
        types.KeyboardButton("🔁 Новый список вопросов")
    )
    keyboard.add(types.KeyboardButton("⛔ Завершить режим"))
    return keyboard