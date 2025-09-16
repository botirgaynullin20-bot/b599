import html
import logging
from datetime import datetime
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ============ SOZLAMALAR ============
TOKEN = "7749344012:AAEaPg-FuKehZUWykH2zExPXHXZLXcovJNQ"
OWNER_ID = 5067550572  # o'z Telegram ID raqamingizni yozing
# ===================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)


def sender_display_and_link(user):
    if user.username:
        return f"@{user.username}", f"https://t.me/{user.username}"
    else:
        return user.full_name or "Ismsiz foydalanuvchi", f"tg://user?id={user.id}"


# /start komandasi – endi foydalanuvchiga faqat oddiy salom beradi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom bu men Botir Anonymous Botman. Men sizni xohlagan xabaringizni anonim tarzda adminga jo'nataman!"
    )


# Matnli xabarlarni egaga yuborish
async def relay_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg_text = update.message.text or ""
    disp, link = sender_display_and_link(user)

    # Faqat egaga yuboriladigan xabar
    admin_text = (
        "<b>Yangi xabar</b>\n\n"
        f"{html.escape(msg_text)}\n\n"
        "<b>Yuboruvchi:</b> "
        f"<a href=\"{html.escape(link)}\">{html.escape(disp)}</a>\n"
        f"ID: <code>{user.id}</code>\n"
        f"Vaqt: <code>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</code>"
    )

    await context.bot.send_message(
        chat_id=OWNER_ID,
        text=admin_text,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )

    # Yuboruvchiga faqat qisqa tasdiq xabari
    await update.message.reply_text("Xabaringiz anonim tarzda yuborildi! Agar javob olishni istasangiz botni o'chirmang")


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, relay_text))

    print("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()
