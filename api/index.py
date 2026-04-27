import os
import requests
from flask import Flask, request

app = Flask(__name__)

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
WHATSAPP_VERIFY_TOKEN = os.environ.get("WHATSAPP_VERIFY_TOKEN")


@app.route("/", methods=["GET"])
def health():
    return "OCRCard Telegram Notifier is running ✅", 200


@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == WHATSAPP_VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}

    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", []) or []
                contacts = value.get("contacts", []) or []
                from_number = contacts[0].get("wa_id") if contacts else "Unknown"

                for msg in messages:
                    body = ""
                    if msg.get("type") == "text":
                        body = msg.get("text", {}).get("body", "")
                    else:
                        body = f"[{msg.get('type', 'unknown')} message]"

                    text = (
                        "🆕 *New Transaction Alert!*\n\n"
                        f"📋 *Message:* {body}\n"
                        f"📞 *From:* {from_number}\n\n"
                        "🔗 [Open Portal](https://sg-portal.ocrcard.com/document-review-v2)"
                    )

                    tg_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
                    payload = {
                        "chat_id": TELEGRAM_CHAT_ID,
                        "text": text,
                        "parse_mode": "Markdown",
                    }
                    resp = requests.post(tg_url, json=payload, timeout=10)
                    print(f"Telegram response: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"Error processing webhook: {e}")

    return "OK", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
