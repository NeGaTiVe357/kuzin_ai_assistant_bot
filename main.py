from config import bot
from logger_utils import write_log
import handlers

print("Бот запущен...")
write_log("BOT_STARTED")

bot.infinity_polling()