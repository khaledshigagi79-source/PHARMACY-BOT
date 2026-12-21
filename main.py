import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 5240443832  # خالد - توصله الطلبات

ASK_PHONE = 1

MEDICINES = {
    1: {"name": "Panadol Extra", "price": 12, "cat": "💊 أدوية"},
    2: {"name": "Augmentin 1g", "price": 38, "cat": "💊 أدوية"},
    3: {"name": "CeraVe Cleanser", "price": 95, "cat": "🧴 عناية"},
    4: {"name": "Vitamin C", "price": 45, "cat": "💊 أدوية"},
}

def main_menu():
    keyboard = [
        [InlineKeyboardButton("💊 أدوية", callback_data="cat_💊 أدوية")],
        [InlineKeyboardButton("🧴 عناية", callback_data="cat_🧴 عناية")],
        [InlineKeyboardButton("🔍 بحث", callback_data="search")],
        [InlineKeyboardButton("🛒 سلة التسوق", callback_data="cart")],
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلا بيك في صيدلية بوت 💊\n\nشن تبي اليوم؟", reply_markup=main_menu())

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    cart = context.user_data.get("cart", {})

    if data.startswith("cat_"):
        cat = data.replace("cat_", "")
        keyboard = []
        for mid, m in MEDICINES.items():
            if m["cat"] == cat:
                keyboard.append([InlineKeyboardButton(f"{m['name']} - {m['price']} د.ل", callback_data=f"med_{mid}")])
        keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="home")])
        await query.edit_message_text(f"{cat}:", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("med_"):
        mid = int(data.replace("med_", ""))
        m = MEDICINES[mid]
        keyboard = [
            [InlineKeyboardButton("➕ أضف للسلة", callback_data=f"add_{mid}")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="home")],
        ]
        await query.edit_message_text(f"💊 {m['name']}\n💰 السعر: {m['price']} د.ل\n\nدواء أصلي ومتوفر في الصيدلية.", reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data.startswith("add_"):
        mid = int(data.replace("add_", ""))
        cart[mid] = cart.get(mid, 0) + 1
        context.user_data["cart"] = cart
        await query.answer("✅ تمت الإضافة للسلة", show_alert=True)
        return

    if data == "cart":
        if not cart:
            await query.edit_message_text("سلتك فاضية 😅", reply_markup=main_menu())
            return
        text = "🛒 سلة التسوق:\n\n"
        total = 0
        for mid, qty in cart.items():
            m = MEDICINES[mid]
            sub = m["price"] * qty
            total += sub
            text += f"{m['name']} × {qty} = {sub} د.ل\n"
        text += f"\n💰 الإجمالي: {total} د.ل"
        keyboard = [
            [InlineKeyboardButton("✅ إتمام الطلب", callback_data="checkout")],
            [InlineKeyboardButton("🗑️ مسح السلة", callback_data="clear")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="home")],
        ]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard))
        return

    if data == "clear":
        context.user_data["cart"] = {}
        await query.edit_message_text("تم مسح السلة 🗑️", reply_markup=main_menu())
        return

    if data == "checkout":
        await query.edit_message_text("📱 ابعت رقم هاتفك باش نتواصلو معاك:")
        return ASK_PHONE

    if data == "home":
        await query.edit_message_text("أهلا بيك في صيدلية بوت 💊\n\nشن تبي اليوم؟", reply_markup=main_menu())
        return

    if data == "search":
        await query.edit_message_text("اكتب اسم الدواء اللي تدور عليه:")
        return

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    phone = update.message.text
    cart = context.user_data.get("cart", {})
    text = "✅ تم استلام طلبك!\n\n"
    total = 0
    admin_text = f"🔔 طلب جديد!\n\n📱 رقم الزبون: {phone}\n\n"
    for mid, qty in cart.items():
        m = MEDICINES[mid]
        sub = m["price"] * qty
        total += sub
        text += f"{m['name']} × {qty}\n"
        admin_text += f"{m['name']} × {qty} = {sub} د.ل\n"
    text += f"\n💰 الإجمالي: {total} د.ل\n📱 هاتفك: {phone}\n\nحنتواصلو معاك قريباً ❤️"
    admin_text += f"\n💰 الإجمالي: {total} د.ل"

    # ابعت للزبون
    await update.message.reply_text(text, reply_markup=main_menu())
    # ابعت ليك انت كـ صاحب الصيدلية
    try:
        await context.bot.send_message(chat_id=ADMIN_ID, text=admin_text)
    except Exception as e:
        print(f"Admin send failed: {e}")

    context.user_data["cart"] = {}
    return ConversationHandler.END

async def search_med(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.message.text.lower()
    found = []
    for mid, m in MEDICINES.items():
        if q in m["name"].lower():
            found.append([InlineKeyboardButton(f"{m['name']} - {m['price']} د.ل", callback_data=f"med_{mid}")])
    if not found:
        await update.message.reply_text("مافيش نتيجة 😅 جرب اسم تاني", reply_markup=main_menu())
    else:
        found.append([InlineKeyboardButton("🔙 رجوع", callback_data="home")])
        await update.message.reply_text("نتائج البحث:", reply_markup=InlineKeyboardMarkup(found))

def main():
    app = Application.builder().token(TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^checkout$")],
        states={ASK_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)]},
        fallbacks=[],
        allow_reentry=True
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_med))
    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
