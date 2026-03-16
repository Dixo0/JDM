from django.conf import settings
from datetime import datetime

db = settings.MONGO_DB
messages_collection = db['chat_messages']

def save_message(user_name, text, car_id=None):
    """Сохраняет сообщение в MongoDB"""
    message_data = {
        "user": user_name,
        "message": text,
        "car_context": car_id,
        "sent_at": datetime.now()
    }
    result = messages_collection.insert_one(message_data)
    return str(result.inserted_id)

def get_chat_history(car_id=None):
    """Достает историю сообщений"""
    query = {"car_context": car_id} if car_id else {}
    messages = messages_collection.find(query).sort("sent_at", 1)
    return list(messages)