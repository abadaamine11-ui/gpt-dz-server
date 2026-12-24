import os, threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes

ADMIN_ID = 6303269208
TOKEN = os.environ.get("SUPPORT_TOKEN")

# سيرفر وهمي باش Render ما يطيحش
app_flask = Flask(__name__)
@app_flask.route('/')
def home():
    return "Support Bot is Live!"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app_flask.run(host="0.0.0.0", port=port)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "مرحبا بيك في دعم BOT TRIDE PRO HK² 🔥\n\n"
        "ابعث رسالتك هنا، والمدير راح يجاوبك في أقرب وقت.\n"
        "رسالتك مشفرة وخاصة 🔒\n\n"
        "💰 للاشتراك: اكتب 'اشتراك' + المدة\n"
        "مثلا: اشتراك 30 يوم"
    )

async def forward_to_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    text = update.message.text or ""
    if user.id != ADMIN_ID:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📩 رسالة جديدة من زبون:\n\n👤 الاسم: {user.first_name}\n🆔 ID: {user.id}\n💬 الرسالة: {text}\n\nباش تجاوبو، انسخ:\n/reply {user.id} جوابك هنا"
        )
        await update.message.reply_text("✅ وصلت رسالتك للمدير، راح يجاوبك قريبا 🔒")

async def reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID:
        return
    if len(context.args) < 2:
        await update.message.reply_text("استعمل: /reply ID الرسالة")
        return
    target_id = int(context.args[0])
    msg = " ".join(context.args[1:])
    await context.bot.send_message(chat_id=target_id, text=f"👑 رد المدير:\n\n{msg}")
    await update.message.reply_text("✅ تم الإرسال للزبون")

if __name__ == "__main__":
    threading.Thread(target=run_flask, daemon=True).start()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reply", reply_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_to_admin))
    app.run_polling()
