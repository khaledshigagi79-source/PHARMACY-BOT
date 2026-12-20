import os
import telebot

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "أهلا بيك في صيدلية بوت 💊\nاكتب اسم الدواء اللي تدور عليه")

@bot.message_handler(func=lambda m: True)
def search(message):
    bot.reply_to(message, f"دورت على: {message.text}\nتوا نضيف قاعدة البيانات...")

print("Bot is running...")
bot.polling(none_stop=True)
