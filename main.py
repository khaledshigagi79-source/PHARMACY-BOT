
from flask import Flask
import threading
import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

# سيرفر وهمي باش Render المجاني يقبل الـ Web Service
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "أهلا بيك في صيدلية بوت 💊\nاكتب اسم الدواء اللي تدور عليه")

@bot.message_handler(func=lambda m: True)
def search(message):
    bot.reply_to(message, f"دورت على: {message.text}\nتوا نضيف قاعدة البيانات...")

print("Bot is running...")
bot.polling(none_stop=True)