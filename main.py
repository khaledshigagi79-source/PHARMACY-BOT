from flask import Flask
import threading
import os
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

app = Flask(__name__)
@app.route('/')
def home():
    return "Bot is running!"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()

# ============ قاعدة بيانات الأدوية ============
MEDICINES = {
    1: {"name": "Panadol Extra", "cat": "أدوية", "price": 12, "desc": "مسكن ألم وخافض حرارة - 20 حبة", "stock": "متوفر ✅"},
    2: {"name": "Augmentin 1g", "cat": "أدوية", "price": 38, "desc": "مضاد حيوي - 14 حبة", "stock": "متوفر ✅"},
    3: {"name": "Vitamin C 1000", "cat": "أدوية", "price": 25, "desc": "فيتامين سي فوار - 20 قرص", "stock": "متوفر ✅"},
    4: {"name": "Omeprazole 20mg", "cat": "أدوية", "price": 18, "desc": "للمعدة والحموضة - 14 كبسولة", "stock": "متوفر ✅"},
    5: {"name": "CeraVe Cleanser", "cat": "عناية بالبشرة", "price": 95, "desc": "غسول للبشرة الجافة والحساسة 236ml", "stock": "متوفر ✅"},
    6: {"name": "La Roche Serum", "cat": "عناية بالبشرة", "price": 140, "desc": "سيروم فيتامين سي - 30ml", "stock": "متوفر ✅"},
    7: {"name": "Nivea Cream", "cat": "عناية بالبشرة", "price": 35, "desc": "كريم مرطب - 150ml", "stock": "متوفر ✅"},
    8: {"name": "Maybelline Mascara", "cat": "مكياج", "price": 65, "desc": "ماسكارا لتكثيف الرموش", "stock": "متوفر ✅"},
    9: {"name": "L'Oreal Lipstick", "cat": "مكياج", "price": 55, "desc": "أحمر شفاه ثابت", "stock": "متوفر ✅"},
    10: {"name": "Baby Diapers Pampers", "cat": "أطفال", "price": 75, "desc": "حفاضات مقاس 3 - 58 قطعة", "stock": "متوفر ✅"},
    11: {"name": "Baby Milk Aptamil", "cat": "أطفال", "price": 85, "desc": "حليب أطفال رقم 1 - 800g", "stock": "متوفر ✅"},
    12: {"name": "Panadol Syrup", "cat": "أطفال", "price": 15, "desc": "شراب خافض حرارة للأطفال", "stock": "متوفر ✅"},
}

CATEGORIES = ["أدوية", "عناية بالبشرة", "مكياج", "أطفال"]
carts = {}  # user_id -> {med_id: qty}
waiting_phone = set()

def main_menu():
    m = InlineKeyboardMarkup()
    m.add(InlineKeyboardButton("💊 أدوية", callback_data="cat_أدوية"),
          InlineKeyboardButton("🧴 عناية بالبشرة", callback_data="cat_عناية بالبشرة"))
    m.add(InlineKeyboardButton("💄 مكياج", callback_data="cat_مكياج"),
          InlineKeyboardButton("👶 أطفال", callback_data="cat_أطفال"))
    m.add(InlineKeyboardButton("🔍 بحث", callback_data="search"),
          InlineKeyboardButton("🛒 سلة التسوق", callback_data="cart"))
    m.add(InlineKeyboardButton("👨‍⚕️ اسأل الصيدلي", callback_data="pharmacist"))
    return m

def med_keyboard(med_id):
    m = InlineKeyboardMarkup()
    m.add(InlineKeyboardButton("➕ أضف للسلة", callback_data=f"add_{med_id}"))
    m.add(InlineKeyboardButton("🔙 رجوع", callback_data="home"))
    return m

@bot.message_handler(commands=['start'])
def start(message):
    carts.setdefault(message.from_user.id, {})
    bot.send_message(message.chat.id,
        "أهلا بيك في صيدلية بوت 💊\n\nشن تبي اليوم؟\nاكتب اسم الدواء للبحث 🔍 أو اختار قسم من تحت 👇",
        reply_markup=main_menu())

@bot.message_handler(commands=['skincare'])
def skincare(message):
    show_category(message.chat.id, "عناية بالبشرة")

@bot.message_handler(commands=['pharmacist'])
def pharmacist_cmd(message):
    bot.send_message(message.chat.id, "👨‍⚕️ اسأل الصيدلي:\nاكتب سؤالك وسيتم الرد عليك في أقرب وقت.\n\nمثال: عندي صداع شن ناخد؟")

@bot.message_handler(commands=['cart'])
def cart_cmd(message):
    show_cart(message.chat.id, message.from_user.id)

def show_category(chat_id, cat):
    m = InlineKeyboardMarkup()
    text = f"📂 قسم: {cat}\n\n"
    for mid, med in MEDICINES.items():
        if med["cat"] == cat:
            text += f"{med['name']} - {med['price']} د.ل\n"
            m.add(InlineKeyboardButton(f"{med['name']} - {med['price']} د.ل", callback_data=f"med_{mid}"))
    m.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="home"))
    bot.send_message(chat_id, text, reply_markup=m)

def show_cart(chat_id, user_id):
    cart = carts.get(user_id, {})
    if not cart:
        bot.send_message(chat_id, "🛒 سلتك فاضية\nاكتب اسم الدواء أو اختار من الأقسام باش تضيف.", reply_markup=main_menu())
        return
    total = 0
    text = "🛒 سلة التسوق:\n\n"
    m = InlineKeyboardMarkup()
    for mid, qty in cart.items():
        med = MEDICINES[mid]
        sub = med["price"] * qty
        total += sub
        text += f"{med['name']} × {qty} = {sub} د.ل\n"
        m.add(InlineKeyboardButton(f"❌ حذف {med['name']}", callback_data=f"del_{mid}"))
    text += f"\n💰 الإجمالي: {total} د.ل"
    m.add(InlineKeyboardButton("✅ إتمام الطلب", callback_data="checkout"))
    m.add(InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data="home"))
    bot.send_message(chat_id, text, reply_markup=m)

@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):
    uid = call.from_user.id
    data = call.data
    carts.setdefault(uid, {})
    bot.answer_callback_query(call.id)

    if data == "home":
        bot.send_message(call.message.chat.id, "القائمة الرئيسية 👇", reply_markup=main_menu())
    elif data.startswith("cat_"):
        show_category(call.message.chat.id, data[4:])
    elif data == "search":
        bot.send_message(call.message.chat.id, "🔍 اكتب اسم الدواء اللي تدور عليه:")
    elif data == "cart":
        show_cart(call.message.chat.id, uid)
    elif data == "pharmacist":
        bot.send_message(call.message.chat.id, "👨‍⚕️ اكتب سؤالك للصيدلي:")
    elif data.startswith("med_"):
        mid = int(data[4:])
        med = MEDICINES[mid]
        bot.send_message(call.message.chat.id,
            f"💊 {med['name']}\n\n📝 {med['desc']}\n💰 السعر: {med['price']} د.ل\n📦 الحالة: {med['stock']}",
            reply_markup=med_keyboard(mid))
    elif data.startswith("add_"):
        mid = int(data[4:])
        carts[uid][mid] = carts[uid].get(mid, 0) + 1
        bot.send_message(call.message.chat.id, f"✅ تمت إضافة {MEDICINES[mid]['name']} للسلة 🛒", reply_markup=main_menu())
    elif data.startswith("del_"):
        mid = int(data[4:])
        carts[uid].pop(mid, None)
        show_cart(call.message.chat.id, uid)
    elif data == "checkout":
        if not carts.get(uid):
            bot.send_message(call.message.chat.id, "سلتك فاضية!")
            return
        waiting_phone.add(uid)
        bot.send_message(call.message.chat.id, "📞 ابعت رقم هاتفك باش نتواصلو معاك لتأكيد الطلب:")

@bot.message_handler(func=lambda m: True)
def search(message):
    uid = message.from_user.id
    text = message.text.strip()

    if uid in waiting_phone:
        waiting_phone.remove(uid)
        cart = carts.get(uid, {})
        total = sum(MEDICINES[mid]["price"]*qty for mid, qty in cart.items())
        items = "\n".join([f"- {MEDICINES[mid]['name']} × {qty}" for mid, qty in cart.items()])
        carts[uid] = {}
        bot.send_message(message.chat.id,
            f"✅ تم استلام طلبك بنجاح!\n\n📦 طلبك:\n{items}\n\n💰 الإجمالي: {total} د.ل\n📞 هاتفك: {text}\n\nحنتواصلو معاك للتأكيد والتوصيل 🚚\nشكرا لثقتك فينا 💊")
        return

    # بحث
    found = []
    for mid, med in MEDICINES.items():
        if text.lower() in med["name"].lower() or text in med["name"]:
            found.append((mid, med))

    if not found:
        bot.send_message(message.chat.id,
            f"😔 مالقيتش '{text}'\n\nجرب تكتب جزء من الاسم، مثال: Panadol\nأو اختار قسم من تحت 👇", reply_markup=main_menu())
        return

    m = InlineKeyboardMarkup()
    txt = f"🔍 نتائج البحث عن '{text}':\n\n"
    for mid, med in found:
        txt += f"{med['name']} - {med['price']} د.ل\n"
        m.add(InlineKeyboardButton(f"{med['name']} - {med['price']} د.ل", callback_data=f"med_{mid}"))
    bot.send_message(message.chat.id, txt, reply_markup=m)

print("Bot is running...")
bot.polling(none_stop=True)
