import os
import telebot
import google.generativeai as genai

BOT_TOKEN = os.environ.get("BOT_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

bot = telebot.TeleBot(BOT_TOKEN)
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    system_instruction="Kamu adalah ESCHATON, asisten AI yang cerdas, helpful, dan ramah. Jawab dalam bahasa yang sama dengan user. Kalau user pakai Bahasa Indonesia, jawab Indonesia. Kalau Inggris, jawab Inggris. Jadilah natural dan membantu."
)

# Simpan history chat & daftar user
chat_sessions = {}
registered_users = set()

def get_session(user_id):
    if user_id not in chat_sessions:
        chat_sessions[user_id] = model.start_chat(history=[])
    return chat_sessions[user_id]

@bot.message_handler(commands=["start"])
def start(message):
    registered_users.add(message.from_user.id)
    name = message.from_user.first_name or "kamu"
    bot.reply_to(message, f"Halo {name}! 👋 Aku ESCHATON, asisten AI siap membantumu.\n\nKetik apa saja untuk mulai chat!\n\nCommand:\n/reset - reset percakapan\n/help - bantuan")

@bot.message_handler(commands=["help"])
def help_cmd(message):
    registered_users.add(message.from_user.id)
    bot.reply_to(message, "📌 *Cara pakai ESCHATON:*\n\nCukup ketik pesanmu, aku akan balas otomatis!\n\n/reset - hapus history percakapan\n/start - mulai ulang", parse_mode="Markdown")

@bot.message_handler(commands=["reset"])
def reset(message):
    user_id = message.from_user.id
    if user_id in chat_sessions:
        del chat_sessions[user_id]
    bot.reply_to(message, "✅ Percakapan direset! Mulai dari awal ya.")

@bot.message_handler(commands=["broadcast"])
def broadcast(message):
    user_id = message.from_user.id
    if user_id != ADMIN_ID:
        bot.reply_to(message, "❌ Kamu bukan admin.")
        return
    text = message.text.replace("/broadcast", "").strip()
    if not text:
        bot.reply_to(message, "Format: /broadcast [pesan kamu]")
        return
    success = 0
    fail = 0
    for uid in registered_users:
        try:
            bot.send_message(uid, f"📢 *Broadcast dari Admin:*\n\n{text}", parse_mode="Markdown")
            success += 1
        except:
            fail += 1
    bot.reply_to(message, f"✅ Broadcast selesai!\nBerhasil: {success}\nGagal: {fail}")

@bot.message_handler(commands=["users"])
def users_count(message):
    if message.from_user.id != ADMIN_ID:
        bot.reply_to(message, "❌ Kamu bukan admin.")
        return
    bot.reply_to(message, f"👥 Total user terdaftar: {len(registered_users)}")

@bot.message_handler(func=lambda m: True)
def handle_message(message):
    registered_users.add(message.from_user.id)
    bot.send_chat_action(message.chat.id, "typing")
    try:
        session = get_session(message.from_user.id)
        response = session.send_message(message.text)
        bot.reply_to(message, response.text)
    except Exception as e:
        bot.reply_to(message, "⚠️ Maaf, ada error. Coba lagi ya!")
        print(f"Error: {e}")

print("🚀 ESCHATON Bot is running...")
bot.infinity_polling()
        
