import os
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes

ADMIN_ID = 6303269208
TOKEN = os.environ.get("SUPPORT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "مرحبا بيك في دعم BOT TRIDE PRO HK² 🔥\n\n"
        "ابعث رسالتك هنا، والمدير راح يجاوبك في أقرب وقت.\n"
        "رسالتك مشفرة وخاصة، ما يشوفها حتى واحد آخر 🔒\n\n"
        "💰 للاشتراك: اكتب 'اشتراك' + المدة اللي تحبها\n"
        "مثلا: اشتراك 30 يوم"
    )

async def forward_to_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    text = update.message.text or ""
    # الزبون يبعث -> يوصلك انت
    if user.id != ADMIN_ID:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📩 رسالة جديدة من زبون:\n\n"
                 f"👤 الاسم: {user.first_name}\n"
                 f"🆔 ID: {user.id}\n"
                 f"💬 الرسالة: {text}\n\n"
                 f"باش تجاوبو، انسخ هاذا:\n"
                 f"/reply {user.id} جوابك هنا"
        )
        await update.message.reply_text("✅ وصلت رسالتك للمدير، راح يجاوبك قريبا 🔒")

async def reply_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # انت تجاوب -> يوصل للزبون، بلا ما يبان اسمك
    if update.message.from_user.id != ADMIN_ID:
        return
    if len(context.args) < 2:
        await update.message.reply_text("استعمل: /reply ID الرسالة")
        return
    target_id = int(context.args[0])
    msg = " ".join(context.args[1:])
    await context.bot.send_message(chat_id=target_id, text=f"👑 رد المدير:\n\n{msg}")
    await update.message.reply_text("✅ تم الإرسال للزبون")

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("reply", reply_cmd))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_to_admin))
app.run_polling()
