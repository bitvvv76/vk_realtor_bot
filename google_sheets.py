import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name(
    "credentials.json",
    scope
)

client = gspread.authorize(creds)

sheet = client.open_by_key("1dKTghWCXNtuhvvD695ZPmj_jZ8WxG-9Dbn09fau18kI").sheet1


def save_to_google_sheets(vk_id, message, contact):

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    sheet.append_row([
        now,
        str(vk_id),
        message,
        contact,
        ""
    ])

    print("✅ Заявка отправлена в Google Sheets")