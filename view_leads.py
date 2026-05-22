import sqlite3

conn = sqlite3.connect("leads.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT id, vk_user_id, first_name, last_name, command, lead_type, message, contact, created_at
    FROM leads
    ORDER BY id DESC
""")

rows = cursor.fetchall()

print("\n📋 ЗАЯВКИ И СООБЩЕНИЯ:\n")

if not rows:
    print("Пока заявок нет.")
else:
    for row in rows:
        lead_id, vk_user_id, first_name, last_name, command, lead_type, message, contact, created_at = row

        print("=" * 50)
        print(f"Заявка №{lead_id}")
        print(f"Имя: {first_name} {last_name}")
        print(f"VK ID: {vk_user_id}")
        print(f"Команда: {command}")
        print(f"Тип лида: {lead_type}")
        print(f"Сообщение: {message}")
        print(f"Контакт: {contact if contact else 'не найден'}")
        print(f"Дата: {created_at}")

print("=" * 50)

conn.close()