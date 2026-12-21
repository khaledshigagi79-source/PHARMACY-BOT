import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")

# غير هنا: حط منتجاتك انت بس - عناية فقط
PRODUCTS = {
    1: {"name": "Garnier Fast Bright غسول جل فيتامين C", "price": 45, "image": "WA0045"},
    2: {"name": "Garnier PureActive جل مقشر يومي", "price": 50, "image": "WA0039"},
    3: {"name": "L'Oréal Bright Reveal كريم SPF 50", "price": 95, "image": "WA0045"},
}

def main_menu():
    keyboard = [
        [InlineKeyboardButton("🧴 منتجات العناية", callback_data="show_all")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلا بيك في متجر العناية 🧴\n\nشن تبي تشوف اليوم؟", reply_markup=main_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "show_all":
        keyboard = []
        for pid, p in PRODUCTS.items():
            keyboard.append([InlineKeyboardButton(f"{p['name']} - {p['price']} د.ل", callback_data=f"prod_{pid}")])
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="home")])
        await query.edit_message_text("🧴 منتجات العناية:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("prod_"):
        pid = int(data.replace("prod_", ""))
        p = PRODUCTS[pid]
        keyboard = [
            [InlineKeyboardButton("🔙 رجوع للمنتجات", callback_data="show_all")],
            [InlineKeyboardButton("🔙 الرئيسية", callback_data="home")],
        ]
        await query.edit_message_text(f"🧴 {p['name']}\n💰 السعر: {p['price']} د.ل\n🖼️ صورة: {p['image']}", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data == "home":
        await query.edit_message_text("أهلا بيك في متجر العناية 🧴\n\nشن تبي تشوف اليوم؟", reply_markup=main_menu())
        return

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
