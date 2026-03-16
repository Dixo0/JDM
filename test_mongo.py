import os
import django
from datetime import datetime

# 1. Настройка окружения
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

# 2. ИМПОРТ твоих функций (убедись, что файл main/services.py существует)
from main.services import save_message, get_chat_history

def test_chat():
    print("🚀 Запуск наполнения MongoDB тестовыми данными...")
    
    try:
        # 3. Сохраняем пачку реальных сообщений
        # car_id — это ID машин из твоей админки MySQL
        save_message("JDM_Lover", "Есть ли доставка во Владивосток?", car_id=1)
        save_message("DriftKing", "S15 на стоке или уже на колах?", car_id=4)
        save_message("Misha", "Цена за Супру окончательная?", car_id=2)
        
        print("✅ Три сообщения успешно улетели в базу!")
        
        # 4. Проверяем, что в базе теперь не пусто
        history = get_chat_history()
        print(f"🔍 Всего сообщений в базе: {len(history)}")
        print(f"Последнее из них: [{history[-1]['user']}]: {history[-1]['message']}")
        
        print("\n🔥 ВСЁ ГОТОВО! Теперь напарник увидит живой чат.")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("Проверь, запущен ли MongoDB Compass!")

if __name__ == "__main__":
    test_chat()