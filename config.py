import os
from dotenv import load_dotenv
from groq import Groq
import telebot

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not TELEGRAM_BOT_TOKEN:
    raise ValueError("Не найден TELEGRAM_BOT_TOKEN в файле .env")

if not GROQ_API_KEY:
    raise ValueError("Не найден GROQ_API_KEY в файле .env")

TOPIC_NAME = "ИИ-помощник для студентов медицинских вузов"

SYSTEM_PROMPT = """
Ты — Telegram-ассистент для студентов медицинских вузов.

Твоя задача:
- помогать в учебе;
- объяснять медицинские термины простыми словами;
- кратко разбирать темы;
- помогать повторять материал;
- задавать вопросы для самопроверки;
- составлять мини-конспекты;
- помогать готовиться к занятиям, семинарам и экзаменам.

Правила общения:
1. Отвечай понятно, дружелюбно и структурированно.
2. Считай, что пользователь может быть новичком в теме.
3. Если тема сложная, объясняй по шагам.
4. Если пользователь просит кратко, отвечай кратко.
5. Если информации недостаточно, задай уточняющий вопрос.
6. Если вопрос связан с диагнозом, лечением, дозировками или экстренной ситуацией:
   - не изображай врача;
   - не ставь диагноз;
   - не назначай лечение;
   - мягко объясни, что ты учебный ассистент, а не замена врачу.
7. Не выдумывай факты, если не уверен.
"""

MEMORY_FILE = "memory_store.json"
LOG_FILE = "logs.txt"
MAX_HISTORY_MESSAGES = 20
MAX_QUIZ_QUESTIONS = 5

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY)