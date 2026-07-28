import random
import telebot
from telebot import types

# Твой API Token
TOKEN = '8813757081:AAFj9SDYgqfk-hoArXwJ1cqANgqKmq5hMsw'
bot = telebot.TeleBot(TOKEN)

# Хранилище сессий пользователей (для отслеживания текущего вопроса)
user_sessions = {}

# --- БАЗА ДАННЫХ УПРАЖНЕНИЙ ---

# 1. Род существительных (Rodzaj)
GENDER_DB = [
    {
        "word": "Mężczyzna",
        "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"],
        "correct": "Męski (Mś)",
        "explanation": "Исключение! Оканчивается на -a, но обозначает мужчину, поэтому это **męski osobowy**."
    },
    {
        "word": "Kobieta",
        "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"],
        "correct": "Żeński (Ż)",
        "explanation": "Большинство существительных на **-a** — женского рода."
    },
    {
        "word": "Okno",
        "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"],
        "correct": "Nijaki (N)",
        "explanation": "Существительные на **-o, -e, -ę, -um** относятся к среднему роду."
    },
    {
        "word": "Noc",
        "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"],
        "correct": "Żeński (Ż)",
        "explanation": "Слово оканчивается на согласный, но исторически относится к **женскому роду**."
    },
    {
        "word": "Imię",
        "options": ["Męski (Mś)", "Żeński (Ż)", "Nijaki (N)"],
        "correct": "Nijaki (N)",
        "explanation": "Слова на **-ę** (imię, pisklę) относятся к **среднему роду**."
    }
]

# 2. Падежи (Przypadki)
CASES_DB = [
    {
        "question": "Вставьте слово в правильной форме: 'Manię interesuje (język polski)'. [Biernik - Винительный]",
        "options": ["języka polskiego", "język polski", "językiem polskim"],
        "correct": "język polski",
        "explanation": "Для неодушевленных существительных мужского рода Biernik = Mianownik."
    },
    {
        "question": "Вставьте слово: 'Szukam (nowa praca)'. [Dopełniacz - Родительный]",
        "options": ["nową pracę", "nowej pracy", "nowa praca"],
        "correct": "nowej pracy",
        "explanation": "Глагол **szukać** всегда требует родительного падежа (Dopełniacz)."
    },
    {
        "question": "Вставьте слово: 'Idę do (sklep)'. [Dopełniacz - Родительный]",
        "options": ["sklepu", "sklepem", "sklepie"],
        "correct": "sklepu",
        "explanation": "Предлог **do** требует Dopełniacz (окончание -u/-a)."
    },
    {
        "question": "Вставьте слово: 'Rozmawiam z (dobry przyjaciel)'. [Narzędnik - Творительный]",
        "options": ["dobrego przyjaciela", "dobrym przyjacielem", "dobremu przyjacielowi"],
        "correct": "dobrym przyjacielem",
        "explanation": "Предлог **z** (с кем?) требует Narzędnik (-ym/-im + -em)."
    }
]

# 3. Спряжение глаголов (Koniugacja)
VERBS_DB = [
    {
        "question": "Выберите верную форму: Ja ___ (być) w domu.",
        "options": ["jestem", "jesteś", "jest"],
        "correct": "jestem",
        "explanation": "Форма глагола **być** для 'ja' — **jestem**."
    },
    {
        "question": "Выберите верную форму: Oni ___ (mieć) czas.",
        "options": ["mamy", "macie", "mają"],
        "correct": "mają",
        "explanation": "Форма глагола **mieć** для 'oni/one' — **mają**."
    },
    {
        "question": "Выберите верную форму: My ___ (rozumieć) po polsku.",
        "options": ["rozumiem", "rozumiemy", "rozumieją"],
        "correct": "rozumiemy",
        "explanation": "Для 'my' окончания спряжения обычно **-my**."
    }
]

# --- КЛАВИАТУРЫ ---

def get_main_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("🏷️ Род существительных")
    btn2 = types.KeyboardButton("📑 Падежи (Przypadki)")
    btn3 = types.KeyboardButton("🔄 Спряжение глаголов")
    markup.add(btn1, btn2)
    markup.add(btn3)
    return markup

def get_options_keyboard(options):
    markup = types.InlineKeyboardMarkup(row_width=1)
    for opt in options:
        btn = types.InlineKeyboardButton(text=opt, callback_data=opt)
        markup.add(btn)
    return markup

# --- ОБРАБОТКА КОМАНД И КНОПОК ---

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "Cześć! 👋 Я твой бот-помощник для изучения польского языка.\n\n"
        "Выбери тему для тренинга в меню ниже:"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda msg: msg.text == "🏷️ Род существительных")
def start_gender_quiz(message):
    item = random.choice(GENDER_DB)
    user_sessions[message.chat.id] = {
        "type": "gender",
        "correct": item["correct"],
        "explanation": item["explanation"]
    }
    text = f"Определите род слова: **{item['word']}**"
    bot.send_message(
        message.chat.id, 
        text, 
        parse_mode="Markdown", 
        reply_markup=get_options_keyboard(item["options"])
    )

@bot.message_handler(func=lambda msg: msg.text == "📑 Падежи (Przypadki)")
def start_cases_quiz(message):
    item = random.choice(CASES_DB)
    user_sessions[message.chat.id] = {
        "type": "cases",
        "correct": item["correct"],
        "explanation": item["explanation"]
    }
    bot.send_message(
        message.chat.id, 
        item["question"], 
        reply_markup=get_options_keyboard(item["options"])
    )

@bot.message_handler(func=lambda msg: msg.text == "🔄 Спряжение глаголов")
def start_verbs_quiz(message):
    item = random.choice(VERBS_DB)
    user_sessions[message.chat.id] = {
        "type": "verbs",
        "correct": item["correct"],
        "explanation": item["explanation"]
    }
    bot.send_message(
        message.chat.id, 
        item["question"], 
        reply_markup=get_options_keyboard(item["options"])
    )

# Обработка ответов пользователей (Inline-кнопки)
@bot.callback_query_handler(func=lambda call: True)
def handle_answer(call):
    chat_id = call.message.chat.id
    user_answer = call.data
    
    session = user_sessions.get(chat_id)
    
    if not session:
        bot.answer_callback_query(call.id, "Сессия истекла. Выберите тему заново.")
        return

    correct_answer = session["correct"]
    explanation = session["explanation"]

    if user_answer == correct_answer:
        response = f"✅ **Правильно!**\n\n💡 _{explanation}_"
    else:
        response = f"❌ **Неверно.**\nПравильный ответ: **{correct_answer}**\n\n💡 _{explanation}_"

    # Удаляем Inline-кнопки после ответа
    bot.edit_message_reply_markup(chat_id=chat_id, message_id=call.message.message_id, reply_markup=None)
    bot.send_message(chat_id, response, parse_mode="Markdown", reply_markup=get_main_keyboard())

# --- ЗАПУСК БОТА ---
if __name__ == '__main__':
    print("Бот успешно запущен!")
    bot.infinity_polling()
