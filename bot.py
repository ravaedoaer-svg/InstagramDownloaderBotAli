# -*- coding: utf-8 -*-
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    CallbackQueryHandler,
    MessageHandler,
    filters
)
import yt_dlp

# توكن البوت (يمكنك أيضا وضعه كمتغير بيئي TOKEN على Railway)
TOKEN = os.getenv("TOKEN") or "8528588967:AAGUCRqKiLqI09P9Af8UkSdDOpIYnzgmcY8"

# تخزين روابط كل مستخدم مؤقتًا
user_links = {}
user_actions = {}

# رسالة البداية
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "مرحبًا! أرسل رابط فيديو إنستغرام، وسأعطيك خيارات التحميل المتقدمة."
    )

# عند إرسال الرابط من المستخدم
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith("http"):
        await update.message.reply_text("❌ هذا لا يبدو كرابط صالح. أرسل رابط إنستغرام صحيح.")
        return

    user_links[update.effective_user.id] = url

    keyboard = [
        [InlineKeyboardButton("تحميل فيديو", callback_data="video")],
        [InlineKeyboardButton("تحميل صوت", callback_data="audio")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "اختر نوع التحميل أولاً:",
        reply_markup=reply_markup
    )

# عند الضغط على أي زر
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id

    try:
        await query.answer()
    except:
        pass

    data = query.data
    url = user_links.get(user_id)

    if not url:
        await query.message.reply_text("❌ أرسل الرابط أولاً قبل الضغط على الزر.")
        return

    # تحميل الصوت
    if data == "audio":
        await query.message.reply_text("⏳ جاري تحميل الصوت...")
        ydl_opts = {
            "format": "bestaudio",
            "outtmpl": "audio.%(ext)s",
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            with open("audio.mp3", "rb") as f:
                await query.message.reply_audio(f)
            os.remove("audio.mp3")
        except Exception as e:
            await query.message.reply_text(f"❌ حدث خطأ: {e}")
        return

    # عند اختيار الفيديو
    if data == "video":
        user_actions[user_id] = "video"
        keyboard = [
            [
                InlineKeyboardButton("1080p", callback_data="1080"),
                InlineKeyboardButton("720p", callback_data="720"),
                InlineKeyboardButton("480p", callback_data="480")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.message.reply_text("اختر جودة الفيديو:", reply_markup=reply_markup)
        return

    # تحميل الفيديو حسب الجودة
    if data in ["1080", "720", "480"]:
        quality = data
        await query.message.reply_text(f"⏳ جاري تحميل الفيديو {quality}p...")

        ydl_opts = {
            "format": f"bestvideo[height<={quality}]+bestaudio/best",
            "outtmpl": "video.%(ext)s"
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            with open("video.mp4", "rb") as f:
                await query.message.reply_video(f)
            os.remove("video.mp4")
        except Exception as e:
            await query.message.reply_text(f"❌ حدث خطأ: {e}")
        return

# تشغيل البوت
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.add_handler(CallbackQueryHandler(button))

print("✅ البوت المتقدم جاهز للعمل...")
app.run_polling()