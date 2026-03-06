import os
import requests
from flask import Flask, request

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")


@app.route("/", methods=["GET"])
def health():
    return "OCRCard Telegram Notifier is running ✅", 200


@app.route("/webhook", methods=["POST"])
def webhook():
    body = request.form.get("Body", "No message body")
    from_number = request.form.get("From", "Unknown")

    message = (
        "🆕 *New Transaction Alert!*\n\n"
        f"📋 *Message:* {body}\n"
        f"📞 *From:* {from_number}\n\n"
        "🔗 [Open Portal](https://sg-portal.ocrcard.com/document-review-v2)"
    )

    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "Markdown",
        }
        resp = requests.post(url, json=payload, timeout=10)
        print(f"Telegram response: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"Error sending Telegram message: {e}")

    twiml = '<?xml version="1.0" encoding="UTF-8"?><Response></Response>'
    return twiml, 200, {"Content-Type": "application/xml"}


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
