import os
from flask import Flask, request
from groq import Groq
import requests as req

BOT_TOKEN = os.environ.get("BOT_TOKEN2")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)
app = Flask(__name__)

STORE_INFO = """
You are a customer service assistant for GlamourStore, a Nigerian fashion store.
Products: Ankara dresses (₦8,000-₦25,000), Casual wear (₦5,000-₦15,000), Accessories (₦2,000-₦8,000)
Delivery: Lagos (1-2 days ₦1,500), Outside Lagos (3-5 days ₦2,500)
Payment: Bank transfer, Opay, Palmpay
Contact: 08012345678
Always be friendly, helpful and respond in the customer's language (English or Pidgin).
"""

def send_message(chat_id, text):
    req.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
             json={"chat_id": chat_id, "text": text})

@app.route("/")
def home():
    return "GlamourStore Bot is running!"

@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    data = request.get_json()
    if "message" in data:
        chat_id = data["message"]["chat"]["id"]
        text = data["message"].get("text", "")
        if text == "/start":
            send_message(chat_id, "👗 Welcome to GlamourStore! I'm your shopping assistant. Ask me anything about our products, prices, delivery or orders!")
        else:
            send_message(chat_id, "Please hold on... ✨")
            response = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": STORE_INFO},
                    {"role": "user", "content": text}
                ],
                model="llama-3.3-70b-versatile",
            )
            send_message(chat_id, response.choices[0].message.content)
    return "OK"

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
