import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
import random
import sqlite3
import re
import os
from dotenv import load_dotenv
from datetime import datetime
from openpyxl import Workbook
from google_sheets import save_to_google_sheets


load_dotenv()

TOKEN = os.getenv("VK_TOKEN")

if not TOKEN:
    raise RuntimeError("VK_TOKEN не найден в .env")

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()

longpoll = VkLongPoll(vk_session)

print("🔥 AI-риелтор запущен!")

def detect_intent(text):
    text = text.lower()

    if "продать" in text or "продаю" in text:
        return "продать"

    if "сдать" in text or "сдаю" in text:
        return "сдать"

    if "аренда" in text or "снять" in text or "ищу аренду" in text:
        return "аренда"

    if "оценить" in text or "оценка" in text or "сколько стоит" in text:
        return "оценка"

    if "ижс" in text or "участок" in text or "дом" in text:
        return "ижс"

    if "купить" in text or "ищу" in text or "квартира" in text:
        return "подбор"

    if "район" in text or "жк" in text:
        return "район"

    return text

def init_db():

    conn = sqlite3.connect("leads.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vk_user_id INTEGER,
        command TEXT,
        message TEXT,
        contact TEXT,
        created_at TEXT
    )
    """)

    conn.commit()
    conn.close()

def extract_contact(message):

    telegram_pattern = r"@\w+"

    telegram = re.search(telegram_pattern, message)

    if telegram:
        return telegram.group()

    digits = re.sub(r"\D", "", message)

    if len(digits) >= 11:
        return digits[-11:]

    return ""


def save_lead(vk_user_id, command, message):

    contact = extract_contact(message)

    conn = sqlite3.connect("leads.db")
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO leads (
        vk_user_id,
        command,
        message,
        contact,
        created_at
    )

    VALUES (?, ?, ?, ?, ?)
    """, (
        vk_user_id,
        command,
        message,
        contact,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

def send_message(user_id, message):

    vk.messages.send(
        user_id=user_id,
        message=message,
        random_id=random.randint(1, 1000000)
    )    

init_db()

for event in longpoll.listen():

    if event.type == VkEventType.MESSAGE_NEW and event.to_me:

        text = event.text.strip()
        text_lower = text.lower()
        user_id = event.user_id

        print(f"Новое сообщение: {text}")

        start_messages = [
            "начать",
            "старт",
            "привет",
            "здравствуйте",
            "добрый день",
            "добрый вечер"
        ]

        if text_lower in start_messages:
            send_message(
                user_id,

                "👋 Здравствуйте!\n\n"
                "Я AI-помощник по недвижимости в Ижевске.\n\n"
                "Помогу:\n"
                "• купить или продать недвижимость\n"
                "• снять или сдать жильё\n"
                "• подобрать район, ЖК или ИЖС\n"
                "• оценить стоимость объекта\n\n"
                "📩 Просто напишите ваш запрос одним сообщением.\n\n"
                "Например:\n\n"
                "«Ищу 2к квартиру до 5 млн в Устиновском районе, тел 89157539925 \n\n"
                "«Продаю дом, участок 10 соток, тел. 89127539925»\n\n"
                "🤝 Для оперативной связи желательно сразу указать номер телефона или Telegram."
            )

            continue

        if text:
            save_lead(user_id, text_lower, text)

            contact = extract_contact(text)
            save_to_google_sheets(user_id, text, contact)

            send_message(
                user_id,

                "✅ Заявка принята!\n\n"
                "Информация передана специалисту.\n"
                "С вами скоро свяжутся.\n\n"
                "Спасибо за обращение!"
            )