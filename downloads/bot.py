import os
import re
import yt_dlp

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = "7891205896:AAFcgZNT11Do_r-D2J8AsLMUfmZAqU3PCrw"

DOWNLOAD_FOLDER = "downloads"

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)


def is_valid_url(url):
    regex = re.compile(
        r'^(https?\:\/\/)?(www\.youtube\.com|youtu\.be|tiktok\.com|instagram\.com)'
    )
    return re.match(regex, url)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أرسل رابط فيديو من يوتيوب أو تيك توك أو انستقرام"
    )


async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    if not is_valid_url(url):
        await update.message.reply_text("الرابط غير مدعوم")
        return

    await update.message.reply_text("جاري التحميل...")

    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_FOLDER}/%(title)s.%(ext)s',
            'format': 'best',
            'quiet': True,
            'noplaylist': True,
            'socket_timeout': 30,

        'extractor_args': {
            'youtube': {
                'player_client': ['android']
            }
             }
    }
            
    

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        with open(file_path, 'rb') as video:
            await update.message.reply_video(
                video=video,
                read_timeout=300,
                write_timeout=300,
                connect_timeout=300,
                pool_timeout=300
            )

        os.remove(file_path)

    except Exception as e:
        await update.message.reply_text(f"خطأ:\\n{str(e)}")


app = (
    ApplicationBuilder()
    .token(TOKEN)
    .read_timeout(300)
    .write_timeout(300)
    .connect_timeout(300)
    .pool_timeout(300)
    .build()
)

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))

print("Bot Running...")
app.run_polling()