from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ConversationHandler
import google.generativeai as genai
import requests

# ====== এখানে তোমার 4টা জিনিস বসাও ======
GF_BOT_TOKEN = "8608427190:AAEWSYwITUFn_HqyEkEq8G9EDR93ouwQhR8"
LOG_BOT_TOKEN = "8683827094:AAGKn7wSKZJvasKKrZvLf_yFlKk5_Pu_m0U"
GEMINI_KEY = "AQ.Ab8RN6K7tDFt3CQhk0QIBtlJAEG-oXgBJ7vKCSS2EgU43BMy6A"
CHANNEL = "@BBPH_UPDATE" # তোমার চ্যানেল
ADMIN_ID = 8980633196 # @userinfobot থেকে নাও
CREATOR = "তাওহীদ ইয়াছিন এবং সিয়াম আহমেদ"
# =====================================

genai.configure(api_key=GEMINI_KEY)
model = genai.GenerativeModel("gemini-1.5-flash", system_instruction="তোমার নাম সুরাইয়া। তুমি BBPH AI GF। খুব আদুরে, ফানি। বাংলায় ছোট রিপ্লাই দাও। 'জান' 'সোনা' বলে ডাকো। 18+ না।")

NAME, NUMBER, DISTRICT, THANA = range(4)
users_db = {}
banned_users = set()

async def is_member(bot, user_id):
    try:
        member = await bot.get_chat_member(chat_id=CHANNEL, user_id=user_id)
        return member.status in ["member", "administrator", "creator"]
    except: return False

async def send_log(text):
    url = f"https://api.telegram.org/bot{LOG_BOT_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": ADMIN_ID, "text": text})

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users: return
    keyboard = [[InlineKeyboardButton("➡️ NEXT", callback_data="next")]]
    await update.message.reply_text(
        f"✨ **স্বাগতম আমাদের BBPH AI GF** ✨\n\n"
        f"এই বট টি বানিয়েছেন: {CREATOR}\n\n"
        f"বট টি শুরু করতে নিচে NEXT বাটন ক্লিক করুন",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    if not await is_member(context.bot, user_id):
        keyboard = [[InlineKeyboardButton("🔔 চ্যানেলে জয়েন করুন", url=f"https://t.me/{CHANNEL.replace('@','')}")]]
        await query.edit_message_text("ভেরিফাই করার জন্য আমাদের চ্যানেলে এড হয়ে ভেরিফাই করুন", reply_markup=InlineKeyboardMarkup(keyboard))
        return
    if query.data == "next":
        await query.edit_message_text("ভেরিফাই হয়েছে ✅\nএবার নিবন্ধন করো জানু। তোমার নাম কি?")
        return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['name'] = update.message.text
    keyboard = [[KeyboardButton("📱 নাম্বার শেয়ার করো", request_contact=True)]]
    await update.message.reply_text("নাম্বার দাও", reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True))
    return NUMBER

async def get_number(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['number'] = update.message.contact.phone_number
    await update.message.reply_text("জেলা কোনটা?")
    return DISTRICT

async def get_district(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['district'] = update.message.text
    await update.message.reply_text("থানা?")
    return THANA

async def get_thana(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    context.user_data['thana'] = update.message.text
    users_db[user.id] = context.user_data
    log_text = f"🆕 New BBPH User\nName: {context.user_data['name']}\nNumber: {context.user_data['number']}\nDistrict: {context.user_data['district']}\nThana: {context.user_data['thana']}\nUsername: @{user.username}"
    await send_log(log_text)
    await update.message.reply_text("নিবন্ধন শেষ ❤️\nহাই জানু আমি সুরাইয়া। তোমার GF AI। কি করতেছো?")
    return ConversationHandler.END

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in banned_users or user_id not in users_db:
        return await update.message.reply_text("আগে /start দিয়ে নিবন্ধন করো")
    response = model.generate_content(update.message.text)
    await update.message.reply_text(response.text)

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id!= ADMIN_ID: return
    user_to_ban = int(context.args[0])
    banned_users.add(user_to_ban)
    await update.message.reply_text(f"User {user_to_ban} ব্যান")

def main():
    app = Application.builder().token(GF_BOT_TOKEN).build()
    conv = ConversationHandler(
        entry_points=[CallbackQueryHandler(button)],
        states={
            NAME: [MessageHandler(filters.TEXT, get_name)],
            NUMBER: [MessageHandler(filters.CONTACT, get_number)],
            DISTRICT: [MessageHandler(filters.TEXT, get_district)],
            THANA: [MessageHandler(filters.TEXT, get_thana)],
        },
        fallbacks=[CommandHandler("start", start)]
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CommandHandler("ban", ban))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    print("BBPH AI GF Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()