import logging
import os

from dotenv import load_dotenv
from telegram import ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from database import add_request, get_last_requests, init_db

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

NAME, SERVICE, TIME, PHONE = range(4)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "Здравствуйте! Давайте оформим заявку.\nКак вас зовут?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return NAME


async def name_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Пожалуйста, введите имя.")
        return NAME
    context.user_data["name"] = text
    await update.message.reply_text("Какая услуга вас интересует?")
    return SERVICE


async def service_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Пожалуйста, укажите услугу.")
        return SERVICE
    context.user_data["service"] = text
    await update.message.reply_text("Какое время вам удобно?")
    return TIME


async def time_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Пожалуйста, укажите удобное время.")
        return TIME
    context.user_data["time"] = text
    await update.message.reply_text("Укажите номер телефона для связи.")
    return PHONE


async def phone_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = (update.message.text or "").strip()
    if not text:
        await update.message.reply_text("Пожалуйста, укажите телефон.")
        return PHONE
    context.user_data["phone"] = text

    user_id = update.effective_user.id
    data = context.user_data

    try:
        add_request(data["name"], data["service"], data["time"], data["phone"], user_id)
    except Exception:
        logger.exception("Не удалось сохранить заявку в базу")
        await update.message.reply_text(
            "Произошла ошибка при сохранении заявки. Попробуйте позже."
        )
        return ConversationHandler.END

    if OWNER_ID:
        try:
            await context.bot.send_message(
                chat_id=OWNER_ID,
                text=(
                    "Новая заявка!\n"
                    f"Имя: {data['name']}\n"
                    f"Услуга: {data['service']}\n"
                    f"Время: {data['time']}\n"
                    f"Телефон: {data['phone']}"
                ),
            )
        except Exception:
            logger.exception("Не удалось отправить уведомление владельцу")

    await update.message.reply_text("Спасибо! Ваша заявка принята, с вами свяжутся.")
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text("Диалог отменён.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END


async def zayavki(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id != OWNER_ID:
        return
    try:
        rows = get_last_requests(10)
    except Exception:
        logger.exception("Не удалось получить заявки из базы")
        await update.message.reply_text("Ошибка при получении заявок.")
        return

    if not rows:
        await update.message.reply_text("Заявок пока нет.")
        return

    lines = []
    for row in rows:
        lines.append(
            f"#{row['id']} | {row['created_at']}\n"
            f"Имя: {row['name']}\nУслуга: {row['service']}\n"
            f"Время: {row['time']}\nТелефон: {row['phone']}"
        )
    await update.message.reply_text("\n\n".join(lines))


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Ошибка при обработке обновления %s", update, exc_info=context.error)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN не задан в .env")

    init_db()

    application = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [
                CommandHandler("start", start),
                MessageHandler(filters.TEXT & ~filters.COMMAND, name_handler),
            ],
            SERVICE: [
                CommandHandler("start", start),
                MessageHandler(filters.TEXT & ~filters.COMMAND, service_handler),
            ],
            TIME: [
                CommandHandler("start", start),
                MessageHandler(filters.TEXT & ~filters.COMMAND, time_handler),
            ],
            PHONE: [
                CommandHandler("start", start),
                MessageHandler(filters.TEXT & ~filters.COMMAND, phone_handler),
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    application.add_handler(conv_handler)
    application.add_handler(CommandHandler("zayavki", zayavki))
    application.add_error_handler(error_handler)

    application.run_polling()


if __name__ == "__main__":
    main()
