import logging
import os
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

from anecdotes import get_anecdote, synthesize

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
# httpx на уровне INFO пишет в лог URL запросов вместе с токеном бота
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("autoboys")

TIMEZONE = ZoneInfo("Asia/Irkutsk")
GREETING_TIME = time(hour=8, tzinfo=TIMEZONE)
GROUP_CHAT_ID = -1001984590263  # актуальный ID автоботовской группы

BIRTHDAYS = {
    "Егора": date(2002, 1, 13),
    "Димы Васильева": date(2001, 3, 19),
    "Гриши": date(2001, 4, 20),
    "Жени": date(2001, 5, 20),
    "Серёги": date(2001, 6, 26),
    "Вовы": date(2001, 8, 27),
    "Димы Кряжева": date(2001, 9, 21),
}

STATUS_COMMANDS = ["Бот", "бот"]
ANECDOTE_COMMANDS = ["Анек", "анек", "Анекдот", "анекдот"]


def birthday_message(today: date) -> str | None:
    """Текст поздравления на указанную дату или None, если именинников нет."""
    people = [
        name for name, born in BIRTHDAYS.items()
        if (born.month, born.day) == (today.month, today.day)
    ]
    if not people:
        return None

    names = "".join(f"✨{name}✨\n" for name in people)
    return (
        f"Друзья, сегодня день рождения у\n{names}"
        "\nПоздравляем его 🎉🎉🎉,\n"
        "а также желаем счастья и здоровья 🤩"
    )


async def congratulate(context: ContextTypes.DEFAULT_TYPE) -> None:
    message = birthday_message(datetime.now(TIMEZONE).date())
    if message:
        await context.bot.send_message(chat_id=GROUP_CHAT_ID, text=message)


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Я жив", do_quote=False)


async def anecdote(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = await get_anecdote()
    await update.message.reply_text(text, do_quote=False)

    audio = await synthesize(text)
    if audio:
        await update.message.reply_voice(audio, do_quote=False)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Произошла ошибка", exc_info=context.error)


def main() -> None:
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise SystemExit("Не задана переменная окружения BOT_TOKEN")

    app = Application.builder().token(token).build()

    # только новые сообщения: без правок и постов каналов
    new_message = filters.UpdateType.MESSAGE
    app.add_handler(MessageHandler(new_message & filters.Text(STATUS_COMMANDS), status))
    app.add_handler(MessageHandler(new_message & filters.Text(ANECDOTE_COMMANDS), anecdote))
    app.add_error_handler(on_error)

    app.job_queue.run_daily(congratulate, time=GREETING_TIME)

    app.run_polling()


if __name__ == "__main__":
    main()
