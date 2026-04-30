import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# ضع التوكن الخاص بك هنا
TOKEN = '8613389304:AAGrl0kMMiAfNSnAiIUGO3JtIX9-ddqu_L8'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_name = "محمد نور" 
    await update.message.reply_text(
        f"مرحباً بك في بوت التحميل الخاص بـ {user_name} ✨\n"
        "أرسل لي أي رابط فيديو (يوتيوب، تيك توك، إلخ) وسأقوم بتحميله بأعلى جودة متاحة."
    )

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    chat_id = update.message.chat_id
    
    # رسالة انتظار
    status_msg = await update.message.reply_text("جاري فحص الرابط واستخراج أعلى جودة (4K/60fps)... ⏳")

    # إعدادات yt-dlp
    ydl_opts = {
        # محاولة جلب جودة 4K مع 60 إطار، وإذا لم تتوفر يجلب الأفضل المتاح
        'format': 'bestvideo[ext=mp4][res<=2160][fps<=60]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'quiet': True,
        'merge_output_format': 'mp4',
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            
            # التأكد من ثبات صيغة mp4 بعد الدمج
            if not os.path.exists(file_path):
                file_path = file_path.rsplit('.', 1)[0] + ".mp4"

        await status_msg.edit_text("تم التحميل بنجاح! جاري الرفع لتلغرام... 🚀")
        
        # إرسال الفيديو مع حقوقك
        with open(file_path, 'rb') as video:
            await context.bot.send_video(
                chat_id=chat_id,
                video=video,
                caption=f"✅ تم التحميل بواسطة أداة محمد نور\n🎬 الجودة: {info.get('format_note', '4K/High')}",
                supports_streaming=True
            )
        
        # تنظيف الملفات بعد الإرسال
        os.remove(file_path)
        await status_msg.delete()

    except Exception as e:
        await status_msg.edit_text(f"عذراً، حدث خطأ أثناء التحميل: {str(e)}")

def main():
    # إنشاء المجلد للتحميلات المؤقتة
    if not os.path.exists('downloads'):
        os.makedirs('downloads')

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))

    print("البوت يعمل الآن...")
    app.run_polling()

if __name__ == '__main__':
    main()
