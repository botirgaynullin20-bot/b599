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
OWNER_ID = 5067550572  # o'zingizning Telegram ID raqamingiz
# ===================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)

# Admin inbox xabari -> foydalanuvchi chat_id xaritasi
ADMIN_INBOX_MAP: dict[int, int] = {}  # {admin_msg_id: user_chat_id}


def sender_display_and_link(user):
    if user.username:
        return f"@{user.username}", f"https://t.me/{user.username}"
    else:
        return user.full_name or "Ismsiz foydalanuvchi", f"tg://user?id={user.id}"


# /start komandasi – foydalanuvchiga oddiy salom
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Bu bot orqali yuborgan xabaringiz anonim tarzda adminga yetkaziladi."
    )


# Oddiy foydalanuvchidan kelgan matnli xabarni adminga uzatish
async def relay_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    msg_text = update.message.text or ""
    disp, link = sender_display_and_link(user)

    # Adminga yuboriladigan xabar (kim yozgani ko'rinadi, havola bosiladigan)
    admin_text = (
        "<b>Yangi xabar</b>\n\n"
        f"{html.escape(msg_text)}\n\n"
        "<b>Yuboruvchi:</b> "
        f"<a href=\"{html.escape(link)}\">{html.escape(disp)}</a>\n"
        f"ID: <code>{user.id}</code>\n"
        f"Vaqt: <code>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</code>"
    )

    # Adminga xabar jo'natamiz VA admin tomondagi message_id ni xaritaga yozamiz
    admin_msg = await context.bot.send_message(
        chat_id=OWNER_ID,
        text=admin_text,
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
    )
    ADMIN_INBOX_MAP[admin_msg.message_id] = user.id

    # Yuboruvchiga qisqa tasdiq
    await update.message.reply_text(
        "Xabaringiz anonim tarzda yuborildi! Admindan javob kelsa shu yerdan ko'rasiz ✅"
    )


# ADMIN: reply-to orqali javob berish (username ko'rinmaydi)
async def admin_reply_bridge(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Faqat admin uchun
    if update.effective_user.id != OWNER_ID:
        return

    # Admin xabari qaysi bot xabariga reply bo'lgan?
    if not update.message or not update.message.reply_to_message:
        return

    replied_id = update.message.reply_to_message.message_id
    target_chat_id = ADMIN_INBOX_MAP.get(replied_id)

    if not target_chat_id:
        await update.message.reply_text(
            "Kimga yuborishni topa olmadim. Iltimos, aynan bot yuborgan xabarga reply qiling."
        )
        return

    # Admin yozgan matnni foydalanuvchiga bot nomidan yuboramiz
    txt = update.message.text or ""
    if not txt:
        await update.message.reply_text("Yuboriladigan matn topilmadi.")
        return

    try:
        await context.bot.send_message(chat_id=target_chat_id, text=txt)
        await update.message.reply_text("Yuborildi ✅")
    except Exception as e:
        log.exception("Admin javob yuborishda xatolik: %s", e)
        await update.message.reply_text("Yuborishda xatolik yuz berdi.")


# ADMIN: /reply <user_id> <matn> zaxira buyruq
async def reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    if len(context.args) < 2:
        await update.message.reply_text("Foydalanish: /reply <user_id> <matn>")
        return

    try:
        target = int(context.args[0])
    except ValueError:
        await update.message.reply_text("user_id butun raqam bo‘lishi kerak.")
        return

    text = " ".join(context.args[1:])
    if not text.strip():
        await update.message.reply_text("Matn bo'sh bo'lmasin.")
        return

    try:
        await context.bot.send_message(chat_id=target, text=text)
        await update.message.reply_text("Yuborildi ✅")
    except Exception as e:
        log.exception("Admin /reply yuborishda xatolik: %s", e)
        await update.message.reply_text("Yuborishda xatolik yuz berdi.")


def main():
    app = Application.builder().token(TOKEN).build()

    # Foydalanuvchi buyruqlari
    app.add_handler(CommandHandler("start", start))

    # Admin buyruqlari
    app.add_handler(CommandHandler("reply", reply_cmd))

    # Foydalanuvchi matnlari -> adminga relay
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, relay_text))

    # Adminning reply-to xabarlari -> foydalanuvchiga uzatish
    app.add_handler(
        MessageHandler(
            filters.User(user_id=OWNER_ID) & filters.REPLY & filters.TEXT,
            admin_reply_bridge,
        )
    )

    print("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()
