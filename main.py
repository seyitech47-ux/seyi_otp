import requests
import time
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

API_URL = "http://147.135.212.197/crapi/s1t/viewstats"
SEVEN1TEL_TOKEN = os.getenv("SEVEN1TEL_TOKEN")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CHECK_INTERVAL = 30
FETCH_RECORDS = 5

last_seen = set()

def get_latest_sms():
    now = datetime.utcnow()
    dt1 = (now - timedelta(minutes=10)).strftime('%Y-%m-%d %H:%M:%S')
    dt2 = now.strftime('%Y-%m-%d %H:%M:%S')

    params = {
        "token": SEVEN1TEL_TOKEN,
        "dt1": dt1,
        "dt2": dt2,
        "records": FETCH_RECORDS
    }

    try:
        response = requests.get(API_URL, params=params)
        result = response.json()

        if result.get("status") == "success":
            return result.get("data", [])
        elif result.get("status") == "error":
            print(f"❌ API Error: {result.get('msg')}")
    except Exception as e:
        print("❌ Unexpected error:", e)
    
    return []

def send_to_telegram(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text
    }
    try:
        requests.post(url, data=payload)
    except Exception as e:
        print("❌ Telegram error:", e)

print("🚀 Bot is running...")

while True:
    messages = get_latest_sms()
    for msg in messages:
        unique_id = f"{msg['dt']}_{msg['num']}_{msg['message'][:10]}"
        if unique_id not in last_seen:
            last_seen.add(unique_id)

            message_text = (
                f"📨 নতুন মেসেজ:\n"
                f"🕒 সময়: {msg['dt']}\n"
                f"📱 নাম্বার: {msg['num']}\n"
                f"🧾 CLI: {msg['cli']}\n"
                f"✉️ মেসেজ: {msg['message']}"
            )

            send_to_telegram(message_text)
    time.sleep(CHECK_INTERVAL)