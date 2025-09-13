from telegram.ext import Updater, CommandHandler
from telegram import Update
from telegram.ext.callbackcontext import CallbackContext
import yt_dlp
import os
import re

BOT_TOKEN = '7532668167:AAEiWSVd7rJaQC0l6Xzvr0rQF93am5nnveM'  # Replace with your Telegram bot token

# Create downloads folder if not exist
os.makedirs("downloads", exist_ok=True)

def start(update: Update, context: CallbackContext):
    welcome_msg = (
        "👋 *Welcome to the Ultimate Video Downloader Bot!*\n\n"
        "⚡ Use the command like this:\n"
        "`/download insta <link>`\n"
        "`/download twitter <link>`\n"
        "`/download fb <link>`\n"
        "`/download audio <link>` (MP3 only)\n\n"
        "🎥 _Get videos & audio from your favorite platforms!_\n\nBY :- @VILAXLORD 😎"
    )
    update.message.reply_text(welcome_msg, parse_mode='Markdown')

def extract_hashtags(text):
    return ' '.join(re.findall(r'#\w+', text))

def download_video(link, audio_only=False):
    ydl_opts = {
        'format': 'bestaudio/best' if audio_only else 'mp4',
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'quiet': True,
        'noplaylist': True,
        'http_headers': {'User-Agent': 'Mozilla/5.0'},
    }

    if audio_only:
        ydl_opts['postprocessors'] = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filename = ydl.prepare_filename(info)
        if audio_only:
            filename = os.path.splitext(filename)[0] + '.mp3'
        description = info.get('description', '')
        return filename, description

def download_command(update: Update, context: CallbackContext):
    args = context.args

    if len(args) < 2:
        update.message.reply_text(
            "⚠️ *Invalid format!*\n\n"
            "Use like: `/download insta <link>`\n"
            "Use like: `/download twitter <link>`\n"
            "Use like: `/download fb <link>`\n"
            "Use like: `/download audio <link>`",
            parse_mode='Markdown'
        )
        return

    platform = args[0].lower()
    link = args[1]
    audio_only = (platform == 'audio')

    update.message.reply_text(f"⏳ *Downloading from {platform.capitalize()}...*\nPlease wait a moment.", parse_mode='Markdown')

    try:
        filepath, description = download_video(link, audio_only=audio_only)

        if os.path.getsize(filepath) <= 49 * 1024 * 1024:
            with open(filepath, 'rb') as f:
                if audio_only:
                    update.message.reply_audio(f, caption="✅ *Here's your audio!*", parse_mode='Markdown')
                else:
                    update.message.reply_video(f, caption=f"✅ Here's your *{platform}* video!", parse_mode='Markdown')

            if platform == 'insta' and not audio_only:
                hashtags = extract_hashtags(description)
                caption_msg = f"*Caption:* \n{description}\n\n*Hashtags:* \n{hashtags if hashtags else 'None'}"
                update.message.reply_text(caption_msg, parse_mode='Markdown')
        else:
            update.message.reply_text("⚠️ *File too large for Telegram!*\nBut it was downloaded successfully.", parse_mode='Markdown')

        # Optional: delete file to save space
        os.remove(filepath)

    except Exception as e:
        update.message.reply_text(f"❌ *Error:* `{str(e)}`", parse_mode='Markdown')

def main():
    updater = Updater(BOT_TOKEN)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("download", download_command))

    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()
    