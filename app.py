import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

WHATSAPP_TOKEN = os.environ.get("WHATSAPP_TOKEN", "")
PHONE_ID = os.environ.get("PHONE_ID", "1451891168009569")
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "onpoint123")

def send_message(to, text):
    url = f"https://graph.facebook.com/v18.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    data = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": text}}
    try:
        requests.post(url, headers=headers, json=data, timeout=10)
    except Exception as e:
        print(e)

@app.route("/")
def home():
    return "OnPoint Drive Bot is running!"

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Verification failed", 403

    data = request.get_json(silent=True) or {}
    try:
        entry = data["entry"][0]["changes"][0]["value"]
        if "messages" in entry:
            msg = entry["messages"][0]
            sender = msg["from"]
            text = msg.get("text", {}).get("body", "").strip().lower()

            if text in ["hi", "hello", "hey", "menu", "1"]:
                reply = "Welcome to OnPoint Drive! 🚗\n\n1. Prices\n2. Book a Lesson\n3. Talk to us\n\nReply with 1, 2 or 3"
            elif text == "2":
                reply = "Great! To book, please send:\nYour Name\nYour Area (e.g Emalahleni)\nCode 8 or Code 10\nWhen you want to start?"
            elif text == "3":
                reply = "You can call / WhatsApp us on this number. We will reply ASAP."
            else:
                reply = "Thanks for messaging OnPoint Drive! Reply with MENU to see options. Prices: Code 10 Lessons from R350. Code 8 from R300. Call us for full price list."

            send_message(sender, reply)
    except Exception as e:
        print("Error:", e)
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
