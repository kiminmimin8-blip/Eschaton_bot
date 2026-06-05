import os
import json
import anthropic
import telebot
from telebot import types

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

bot = telebot.TeleBot(BOT_TOKEN)
client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Simpan history chat & daftar user
chat_histories = {}
registered_users = set()

SYSTEM_PROMPT = """Kamu adalah ESCHATON, asisten AI yang cerdas, helpful, dan ramah. 
Jawab dalam bahasa yang sama dengan user. Kalau user pakai Bahasa Indonesia, jawab Indonesia. 
Kalau Inggris, jawab Inggris. Jadilah natural dan membantu."""

def get_history(user_id):
    if user_id not in chat_histories:
        chat_histories[user_id] = []
    return chat_histories[user_id]

def ask_claude(user_id, user_message):
    history = get_history(user_id)
    history.append({"role": "user", "content": user_message})
    
    # Batasi history 20 pesan terakhir
    if len(history) > 20:
        history = history[-20:]
        chat_histories[user_id] = history
    
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=history
    )
    
    reply = response.content[0].text
    history.append({"role": "assistant", "content": reply})
    return reply

@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.from_user.id
    registered_users.add(user_id)
    name = message.from_user.first_name or "kamu"
    bot.reply_to(message, f"Halo {name}! 👋 Aku ESCHATON, asisten AI siap membantumu.\n\nKetik apa saja untuk mulai chat!\n\nCommand:\n/reset - reset percakapan\n/help - bantuan")

@bot.message_handler(commands=["help"])
def help_cmd(message):
    registered_users.add(message.from_user.id)
    bot.reply_to(message, "📌 *Cara pakai ESCHATON:*\n\nCukup ketik pesanmu, aku akan balas otomatis!\n\n/reset - hapus history percakapan\n/start - mulai ulang", parse_mode="Markdown")

@bot.message_handler(commands=["reset"])
def reset(message):
    user_id = message.from_user.id
    chat_histories[user_id] = []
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
    user_id = message.from_user.id
    registered_users.add(user_id)
    user_text = message.text
    
    bot.send_chat_action(message.chat.id, "typing")
    
    try:
        reply = ask_claude(user_id, user_text)
        bot.reply_to(message, reply)
    except Exception as e:
        bot.reply_to(message, "⚠️ Maaf, ada error. Coba lagi ya!")
        print(f"Error: {e}")

print("🚀 ESCHATON Bot is running...")
bot.infinity_polling()
