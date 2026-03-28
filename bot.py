import io
import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from engine import ImageEngine
from templates import TemplateGenerator

# إعداد السجلات (Logging)
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

class ProductBot:
    """
    بوت تليجرام تلقائي: يرسل النتيجة النهائية فوراً على قالب ثابت.
    """
    
    def __init__(self, token: str):
        self.token = token
        self.engine = ImageEngine()
        self.templates = TemplateGenerator()

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """رسالة الترحيب"""
        await update.message.reply_text(
            "هلو حبيبي دز الصورة"
        )

    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """استقبال الصورة ومعالجتها وإرسال النتيجة فوراً"""
        user_id = update.effective_user.id
        photo_file = await update.message.photo[-1].get_file()
        
        # تحميل الصورة في الذاكرة
        photo_bytes = await photo_file.download_as_bytearray()
        
        status_msg = await update.message.reply_text("✨ يتم...")
        
        try:
            # 1. مسح الخلفية بالذكاء الاصطناعي (باستخدام API الخاص بك في engine.py)
            product_no_bg = self.engine.remove_background(bytes(photo_bytes))
            
            # 2. استخدام القالب الأول (Template 1) مباشرة وبدون أزرار
            template_id = "template_1"
            template_pil = self.templates.get_template(template_id)
            config = self.templates.get_config(template_id)
            
            # 3. الدمج الهندسي الثابت (بدون ظلال وبحجم محدد)
            final_image = self.engine.process_and_composite(product_no_bg, template_pil, config)
            
            # 4. إرسال النتيجة النهائية فوراً
            output_buffer = io.BytesIO()
            final_image.save(output_buffer, format='PNG', quality=100)
            output_buffer.seek(0)
            
            await update.message.reply_photo(
                photo=output_buffer,
            )
            
            # حذف رسالة الحالة "جاري المعالجة"
            await status_msg.delete()

        except Exception as e:
            logger.error(f"Error: {e}")
            await status_msg.edit_text("❌ عذراً، حدث خطأ أثناء المعالجة الفورية. تأكد من مفتاح API في engine.py.")

    def run(self):
        """تشغيل البوت"""
        application = Application.builder().token(self.token).build()
        
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        
        logger.info("Bot started in automatic mode...")
        application.run_polling()


if __name__ == "__main__":
    # سيقوم Koyeb بقراءة التوكن من الإعدادات التي سنضبطها لاحقاً
    token = os.getenv("BOT_TOKEN") 
    if not token:
        print("Error: BOT_TOKEN variable is not set!")
    else:
        bot = ProductBot(token)
        bot.run()
