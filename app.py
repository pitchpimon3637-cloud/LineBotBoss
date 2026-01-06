from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, TextSendMessage

import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

app = Flask(__name__)

# ================= LINE BOT =================
# ใส่ Token และ Secret ของคุณตรงนี้เลย
LINE_CHANNEL_ACCESS_TOKEN = "6HhFHoRqmFtJxPEoeNQDUhLeJMYwPKcIWsYCeL1qgMQzKqnqPIT1QnwI8FIJfahSs7K39PpYCD1uJiunfeMZgbpF5fyxu1Qy17/eNyM63BypK3nwPAqduXHIOeLskCqP2pxrGHo7NjNJsIm/4kvZwAdB04t89/1O/w1cDnyilFU="
LINE_CHANNEL_SECRET = "f6024f9e58fd84c86cab7f7e5f77914f"

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

# ================= Google Sheets =================
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("BossSchedule").sheet1  # ชื่อ Sheet ของคุณ

def get_today_boss():
    # ได้ชื่อวันเป็น Monday, Tuesday...
    today = datetime.now().strftime("%A")
    data = sheet.get_all_records()
    bosses_today = [f"{row['เวลา']} - {row['บอส']}" for row in data if row['วัน'] == today]
    if bosses_today:
        return "\n".join(bosses_today)
    else:
        return "วันนี้ไม่มีบอส"

# ================= Webhook =================
@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers.get('X-Line-Signature', '')
    body = request.get_data(as_text=True)
    try:
        handler.handle(body, signature)
    except InvalidSignatureError:
        abort(400)
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    text = event.message.text.lower()
    if "บอสวันนี้" in text:
        reply = get_today_boss()
    else:
        reply = "พิมพ์ 'บอสวันนี้' เพื่อดูบอส"
    line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
