import os
import django
import asyncio
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# --- 1. НАСТРОЙКА ОКРУЖЕНИЯ DJANGO ---
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.conf import settings
from main.models import LegendCar

# Подключаем MongoDB
db = settings.MONGO_DB
messages_collection = db['chat_messages']

TOKEN = '8235433688:AAHkTOhArTJaTJIYXmJnW1riV5DM_L99iyo'

# Сюда запишется ID чата после команды /start
admin_chat_id = None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Регистрация админа в системе"""
    global admin_chat_id
    admin_chat_id = update.effective_chat.id
    await update.message.reply_text(
        f"🏎️ JDM PILOT BRIDGE v2.1 (PHOTO SUPPORTED)\n"
        f"Система активна. Твой ID: {admin_chat_id}\n"
        f"Чтобы отправить фото или текст, используй REPLY на сообщение юзера."
    )

async def handle_admin_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ловим ответ (текст или фото) и шлем юзеру"""
    global admin_chat_id
    
    if admin_chat_id and update.effective_chat.id == admin_chat_id:
        if update.message.reply_to_message:
            original_text = update.message.reply_to_message.text
            
            try:
                # Достаем имя пилота
                target_user = original_text.split("👤 Pilot: ")[1].split("\n")[0].strip()
            except Exception:
                await update.message.reply_text("❌ Ошибка: Отвечай реплаем именно на уведомление!")
                return

            final_message = ""
            
            # Если прислали ФОТО
            if update.message.photo:
                # Берем самое качественное фото
                file_id = update.message.photo[-1].file_id
                file = await context.bot.get_file(file_id)
                img_url = file.file_path # Ссылка на файл в ТГ
                
                # Формируем HTML для отображения на сайте
                caption = update.message.caption if update.message.caption else ""
                final_message = f'<img src="{img_url}" class="chat-img" style="max-width:100%; border-radius:10px; margin-top:5px;"><br>{caption}'
                print(f"📸 Фото получено: {img_url}")
            
            # Если прислали просто ТЕКСТ
            elif update.message.text:
                final_message = update.message.text

            if final_message:
                messages_collection.insert_one({
                    "target_user": target_user,
                    "user": "Admin (Garage)",
                    "message": final_message,
                    "sent_at": datetime.now(),
                    "is_admin": True
                })
                await update.message.reply_text(f"✅ Отправлено для {target_user}")
        else:
            await update.message.reply_text("⚠️ Используй 'Ответить' на сообщение юзера.")

async def check_new_messages(context: ContextTypes.DEFAULT_TYPE):
    """Фоновая проверка новых сообщений в MongoDB"""
    global admin_chat_id
    if admin_chat_id:
        new_msg = messages_collection.find_one({"notified": False, "is_admin": False})
        
        if new_msg:
            user_name = new_msg.get('user', 'GUEST')
            user_text = new_msg.get('message') or "(пусто)"
            car_id = new_msg.get('car_id', 0)
            
            car_info = "Общий вопрос"
            if car_id and car_id != "0":
                try:
                    car = LegendCar.objects.get(id=car_id)
                    car_info = f"Unit: {car.brand} {car.model_name} ({car.year}г.)"
                except:
                    car_info = f"Unit ID: {car_id}"

            report = (
                f"🔔 НОВЫЙ СИГНАЛ!\n\n"
                f"👤 Pilot: {user_name}\n"
                f"🚗 {car_info}\n"
                f"💬 Message: {user_text}"
            )
            
            try:
                await context.bot.send_message(chat_id=admin_chat_id, text=report)
                messages_collection.update_one({"_id": new_msg["_id"]}, {"$set": {"notified": True}})
            except Exception as e:
                print(f"❌ Ошибка отправки: {e}")

if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    
    # Слушаем и текст, и фото в одном хендлере
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO) & (~filters.COMMAND), handle_admin_reply))
    
    if app.job_queue:
        app.job_queue.run_repeating(check_new_messages, interval=3, first=1)
    
    print("🤖 Бот bot.py v2.1 запущен. Режим PHOTO: ACTIVE")
    app.run_polling()