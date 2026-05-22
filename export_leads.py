import sqlite3
import os
from openpyxl import Workbook

conn = sqlite3.connect("leads.db")
cursor = conn.cursor()

cursor.execute("""
    SELECT id, vk_user_id, command, message, contact, created_at
    FROM leads
    ORDER BY id DESC
""")

rows = cursor.fetchall()

wb = Workbook()
ws = wb.active
ws.title = "Заявки"

headers = [
    "ID",
    "VK ID",
    "Команда",
    "Сообщение",
    "Контакт",
    "Дата"
]

ws.append(headers)

for row in rows:
    ws.append(row)

ws.column_dimensions["A"].width = 8
ws.column_dimensions["B"].width = 18
ws.column_dimensions["C"].width = 30
ws.column_dimensions["D"].width = 60
ws.column_dimensions["E"].width = 20
ws.column_dimensions["F"].width = 22

os.makedirs("exports", exist_ok=True)
wb.save("exports/leads_export.xlsx")

conn.close()

print("✅ Excel файл создан: exports/leads_export.xlsx")