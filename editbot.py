⎯‌꯭꯭꯭꯭᪵𝁘ໍ𓄼꯭ 𝛊 ꯭𝛖 ꯭𝛓 ꯭𝛊 ꯭𝖋 ꯭𝛆 ꯭᱂ ༎‌꯭꯭꯭♡〭〬𓆪꯭⟶᯦꯭꯭꯭✗꯭♡᪵:
import sqlite3
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    CommandHandler,
    filters
)
from telegram.error import BadRequest

BOT_TOKEN = "8084052110:AAGaVRDrhb2aOqgjLvj7GLiAKlHf4SDC1Gg"

# ---------------- DATABASE ----------------

conn = sqlite3.connect("authorized.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS authorized_users (
    chat_id INTEGER,
    user_id INTEGER
)
""")
conn.commit()

def add_user(chat_id, user_id):
    cursor.execute(
        "INSERT INTO authorized_users (chat_id, user_id) VALUES (?, ?)",
        (chat_id, user_id)
    )
    conn.commit()

def remove_user(chat_id, user_id):
    cursor.execute(
        "DELETE FROM authorized_users WHERE chat_id=? AND user_id=?",
        (chat_id, user_id)
    )
    conn.commit()

def is_authorized(chat_id, user_id):
    cursor.execute(
        "SELECT 1 FROM authorized_users WHERE chat_id=? AND user_id=?",
        (chat_id, user_id)
    )
    return cursor.fetchone() is not None

# ---------------- HELPERS ----------------

async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int) -> bool:
    chat = update.effective_chat
    member = await chat.get_member(user_id)
    return member.status in ["administrator", "creator"]

# ---------------- COMMANDS ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    username = f"@{user.username}" if user.username else user.first_name

    await update.message.reply_text(
        f"👋 Welcome {username}!\n\n"
        "🤖 I am an Edit Guard Bot.\n"
        "✏️ I automatically delete edited messages in groups.\n\n"
        "🔹 Admins are ignored\n"
        "🔹 Authorized users are allowed\n\n"
        "Use /authorize or /unauthorize (reply) to manage users.\n"
        "Enjoy a clean chat! 🚀"
    )

async def authorize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("❌ Reply to a user's message.")
        return

    admin_id = update.effective_user.id
    chat_id = update.effective_chat.id

    if not await is_admin(update, context, admin_id):
        await update.message.reply_text("⚠️ Only admins can use this.")
        return

    user_id = update.message.reply_to_message.from_user.id
    add_user(chat_id, user_id)

    await update.message.reply_text("✅ User authorized permanently.")

async def unauthorize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message:
        await update.message.reply_text("❌ Reply to a user's message.")
        return

    admin_id = update.effective_user.id
    chat_id = update.effective_chat.id

    if not await is_admin(update, context, admin_id):
        await update.message.reply_text("⚠️ Only admins can use this.")
        return

    user_id = update.message.reply_to_message.from_user.id
    remove_user(chat_id, user_id)

    await update.message.reply_text("❌ User unauthorized.")

# ---------------- EDIT HANDLER ----------------

async def edited_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.edited_message
    if not msg:
        return

    chat_id = msg.chat.id
    user_id = msg.from_user.id

    if await is_admin(update, context, user_id):
        return

    if is_authorized(chat_id, user_id):
        return

    try:
        mention = (
            f"@{msg.from_user.username}"
            if msg.from_user.username
            else msg.from_user.first_name
        )

        await msg.delete()

        await context.bot.send_message(
            chat_id=chat_id,
            text=f"✏️ {mention}, edited messages are not allowed 🚫"
        )

    except BadRequest:
        pass

# ---------------- MAIN ----------------

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("authorize", authorize))
    app.add_handler(CommandHandler("unauthorize", unauthorize))
    app.add_handler(
        MessageHandler(filters.UpdateType.EDITED_MESSAGE, edited_message_handler)
    )

    print("🤖 Edit Guard Bot Running Successfully")
    app.run_polling()

if __name__ == "__main__":
    main()
