import telebot
import os
import sqlite3
from telebot import types

TOKEN = "8381839257:AAH-FSIdrA6oFbpA_er1vLAKwlN4-xVy1e8"
ADMIN_ID = 1438837962
CHANNEL = "@topkinoneww"
FORCE_CHANNEL = "@topkinoneww"

bot = telebot.TeleBot(TOKEN)
bot.remove_webhook()

# ================= DATABASE =================
db = sqlite3.connect("database.db", check_same_thread=False)
sql = db.cursor()

sql.execute("""
CREATE TABLE IF NOT EXISTS movies(
    code TEXT PRIMARY KEY,
    name TEXT,
    file_id TEXT
)
""")

sql.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY
)
""")
db.commit()

# ================= FUNCTIONS =================
def is_member(user_id):
    try:
        status = bot.get_chat_member(FORCE_CHANNEL, user_id).status
        return status in ["member", "administrator", "creator"]
    except:
        return False

def add_user(user_id):
    sql.execute("INSERT OR IGNORE INTO users VALUES(?)", (user_id,))
    db.commit()

# ================= START =================
@bot.message_handler(commands=['start'])
def start(message):
    add_user(message.from_user.id)

    if not is_member(message.from_user.id):
        bot.send_message(
            message.chat.id,
            f"❗ Botdan foydalanish uchun kanalga a’zo bo‘ling:\n"
            f"{FORCE_CHANNEL}\n\n"
            "A’zo bo‘lgach /start bosing"
        )
        return

    if message.from_user.id == ADMIN_ID:
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.add("➕ Kino qo‘shish", "📋 Kinolar", "📊 Statistika")
        bot.send_message(message.chat.id, "👑 ADMIN PANEL", reply_markup=kb)
    else:
        bot.send_message(
            message.chat.id,
            "🎬 Kino bot\n"
            "Kino kodini yuboring (masalan: #101)"
        )

# ================= ADMIN PANEL =================
@bot.message_handler(func=lambda m: m.text == "➕ Kino qo‘shish" and m.from_user.id == ADMIN_ID)
def admin_add(message):
    msg = bot.send_message(message.chat.id, "🔢 Kino kodini yozing (#101):")
    bot.register_next_step_handler(msg, get_code)

def get_code(message):
    code = message.text.strip()
    msg = bot.send_message(message.chat.id, "🎬 Kino nomini yozing:")
    bot.register_next_step_handler(msg, get_name, code)

def get_name(message, code):
    name = message.text.strip()
    msg = bot.send_message(message.chat.id, "📎 Kino videosini yuboring:")
    bot.register_next_step_handler(msg, get_video, code, name)

def get_video(message, code, name):
    if not message.video:
        bot.send_message(message.chat.id, "❌ Video yuboring")
        return

    file_id = message.video.file_id

    bot.send_video(
    chat_id=CHANNEL,
    video=file_id,
    caption=f"🎬 {name}\n🔢 Kod: {code}\n\n{CHANNEL}",
    supports_streaming=True
)


    sql.execute(
        "INSERT OR REPLACE INTO movies VALUES(?,?,?)",
        (code, name, file_id)
    )
    db.commit()

    bot.send_message(message.chat.id, "✅ Kino qo‘shildi")

@bot.message_handler(func=lambda m: m.text == "📋 Kinolar" and m.from_user.id == ADMIN_ID)
def list_movies(message):
    sql.execute("SELECT code,name FROM movies")
    rows = sql.fetchall()

    if not rows:
        bot.send_message(message.chat.id, "Hozircha kino yo‘q")
        return

    text = "🎞 Kinolar:\n"
    for r in rows:
        text += f"{r[0]} — {r[1]}\n"

    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "📊 Statistika" and m.from_user.id == ADMIN_ID)
def stats(message):
    sql.execute("SELECT COUNT(*) FROM movies")
    movies = sql.fetchone()[0]

    sql.execute("SELECT COUNT(*) FROM users")
    users = sql.fetchone()[0]

    bot.send_message(
        message.chat.id,
        f"📊 Statistika:\n"
        f"👤 Foydalanuvchilar: {users}\n"
        f"🎬 Kinolar: {movies}"
    )

# ================= USER SEARCH =================
@bot.message_handler(func=lambda m: True)
def search(message):
    if not is_member(message.from_user.id):
        bot.send_message(message.chat.id, f"❗ Avval {FORCE_CHANNEL} kanaliga a’zo bo‘ling")
        return

    code = message.text.strip()

    sql.execute("SELECT file_id FROM movies WHERE code=?", (code,))
    row = sql.fetchone()

    if row:
        bot.send_video(message.chat.id, row[0])
    else:
        bot.send_message(message.chat.id, "❌ Bunday kodli kino topilmadi")

print("🔥 PRO KINO BOT ISHGA TUSHDI")
from flask import Flask, request

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return "Bot is running", 200

@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
    bot.process_new_updates([
        telebot.types.Update.de_json(request.stream.read().decode("utf-8"))
    ])
    return "OK", 200

bot.remove_webhook()
bot.set_webhook(url=f"https://kino-bot-ic2m.onrender.com/{TOKEN}")

app.run(host="0.0.0.0", port=10000)


