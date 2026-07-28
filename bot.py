import os
import random
import threading
from flask import Flask
import telebot
from telebot import types

# 1. Запускаем фейковый веб-сервер, чтобы Render считал сервис активным (Free Web Service)
app = Flask('')

@app.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

# Запускаем Flask в отдельном потоке
threading.Thread(target=run_flask, daemon=True).start()

# 2. Основной код бота
TOKEN = '8813757081:AAFj9SDYgqfk-hoArXwJ1cqANgqKmq5hMsw'
bot = telebot.TeleBot(TOKEN)

user_sessions = {}

# --- БАЗЫ ДАННЫХ ---
GENDER_DB = [
    {"word": "Mężczyzna", "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"], "correct": "Męski (Mś)", "explanation": "Исключение! Оканчивается на -a, но это мужской род."},
    {"word": "Kobieta", "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"], "correct": "Żeński (Ż)", "explanation": "Большинство слов на -a — женского рода."},
    {"word": "Okno", "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"], "correct": "Nijaki (N)", "explanation": "Слова на -o, -e, -ę — средний род."}
]

CASES_DB = [
    {"question": "Manię interesuje (język polski). [Biernik]", "options": ["języka polskiego", "język polski", "językiem polskim"], "correct": "język polski", "explanation": "Неодушевленный мужской род в Biernik не меняется."},
    {"question": "Szukam (nowa praca). [Dopełniacz]", "options": ["nową pracę", "nowej pracy", "nowa praca"], "correct": "nowej pracy", "explanation": "Глагол szukać требует Dopełniacz."}
]

VERBS_DB = [
    {"question": "Ja ___ (być) w domu.", "options": ["jestem", "jesteś", "jest"], "correct": "jestem", "explanation": "Być для 'Ja' = jestem."},
    {"question": "Oni ___ (mieć) czas.", "options": ["mamy", "macie", "mają"], "correct": "mają", "explanation": "Mieć для 'Oni' = mają."}
]

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🏷️ Род существительных", "📑 Падежи (Przypadki)")
    markup.add("🔄 Спряжение глаголов")
    return markup

def get_options_keyboard(options):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for opt in options:
        markup.add(types.InlineKeyboardButton(text=opt, callback_data=opt))
    return markup

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.send_message(message.chat.id, "Cześć! 👋 Выбери тему:", reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda msg: msg.text == "🏷️ Род существительных")
def start_gender(message):
    item = random.choice(GENDER_DB)
    user_sessions[message.chat.id] = item
    bot.send_message(message.chat.id, f"Определите род: **{item['word']}**", parse_mode="Markdown", reply_markup=get_options_keyboard(item["options"]))

@bot.message_handler(func=lambda msg: msg.text == "📑 Падежи (Przypadki)")
def start_cases(message):
    item = random.choice(CASES_DB)
    user_sessions[message.chat.id] = item
    bot.send_message(message.chat.id, item["question"], reply_markup=get_options_keyboard(item["options"]))

@bot.message_handler(func=lambda msg: msg.text == "🔄 Спряжение глаголов")
def start_verbs(message):
    item = random.choice(VERBS_DB)
    user_sessions[message.chat.id] = item
    bot.send_message(message.chat.id, item["question"], reply_markup=get_options_keyboard(item["options"]))

@bot.callback_query_handler(func=lambda call: True)
def handle_answer(call):
    chat_id = call.message.chat.id
    session = user_sessions.get(chat_id)
    if not session:
        return
    
    if call.data == session["correct"]:
        res = f"✅ **Правильно!**\n\n💡 {session['explanation']}"
    else:
        res = f"❌ **Неверно.** Ответ: **{session['correct']}**\n\n💡 {session['explanation']}"
    
    bot.edit_message_reply_markup(chat_id=chat_id, message_id=call.message.message_id, reply_markup=None)
    bot.send_message(chat_id, res, parse_mode="Markdown", reply_markup=get_main_keyboard())

bot.infinity_polling()
