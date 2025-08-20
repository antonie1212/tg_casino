import telebot
import random
import time
import json
import os
from telebot import types

TOKEN = '8335268900:AAGpXY2s5ammURQDuQjDWesqO42xAvZr9u0'
bot = telebot.TeleBot(TOKEN)

DATA_FILE = "users.json"

# Încarcă datele la început
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
else:
    data = {}

def save_data():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

def get_user(chat_id):
    str_id = str(chat_id)
    if str_id not in data:
        data[str_id] = {"attempts": 25, "points": 150}
        save_data()
    return data[str_id]

def create_markup():
    markup = types.InlineKeyboardMarkup(row_width=2)
    rosu_btn = types.InlineKeyboardButton("🔴 Roșu", callback_data='rosu')
    negru_btn = types.InlineKeyboardButton("⚫ Negru", callback_data='negru')
    buy_btn = types.InlineKeyboardButton("💳 Cumpără 10 încercări", callback_data='buy')
    markup.add(rosu_btn, negru_btn)
    markup.add(buy_btn)
    return markup

@bot.message_handler(commands=['start'])
def start_game(message):
    print(f"User {message.from_user.id} started the game.")
    chat_id = message.chat.id
    user = get_user(chat_id)

    markup = create_markup()
    bot.send_message(chat_id, "🎰 *Bine ai venit la Ruleta Telegram!*", parse_mode="Markdown", reply_markup=markup)
    time.sleep(1)
    bot.send_message(chat_id, f"🎟️ Ai {user['attempts']} încercări gratuite.", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data in ['rosu', 'negru', 'buy'])
def handle_buttons(call):
    chat_id = call.message.chat.id
    data_type = call.data
    user = get_user(chat_id)
    markup = create_markup()

    if data_type == 'buy':
        if user["points"] >= 100:
            user["points"] -= 100
            user["attempts"] += 10
            save_data()
            bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
            print(f"User {chat_id} a cumparat incercari ✅✅✅✅✅✅✅✅✅✅✅✅✅. New attempts: {user['attempts']}, points: {user['points']}")
            bot.send_message(chat_id, f"✅ Ai cumpărat 10 încercări!\nÎncercări: {user['attempts']}", reply_markup=markup)
        else:
            bot.answer_callback_query(call.id, "⚠️ Nu ai suficiente puncte!")

    elif data_type in ['rosu', 'negru']:
        if user["attempts"] <= 0:
            bot.answer_callback_query(call.id, "❌ N-ai încercări. Cumpără mai multe!")
            return

        user["attempts"] -= 1
        outcome = random.choice(['rosu', 'negru'])
        save_data()

        try:
            with open("roulette-5303_256.gif", "rb") as gif:
                bot.send_animation(chat_id, gif, caption="🔄 Ruleta...")
        except:
            bot.send_message(chat_id, "🔄 Ruleta se învârte...")

        time.sleep(1.2)

        if data_type == outcome:
            print(f"User {chat_id} a câștigat! {data_type.upper()} a căzut.")
            user["points"] += 10
            result = f"✅ A căzut pe *{outcome.upper()}*! Ai câștigat 10 puncte! 🎉"
        else:
            print(f"User {chat_id} a pierdut! {data_type.upper()} nu a căzut.")
            user["points"] -= 5
            result = f"❌ A căzut pe *{outcome.upper()}*. Ai pierdut 5 puncte. 😔"

        save_data()
        bot.edit_message_reply_markup(chat_id, call.message.message_id, reply_markup=None)
        bot.send_message(
            chat_id,
            f"{result}\nPuncte: {user['points']}\nÎncercări: {user['attempts']}",
            parse_mode="Markdown",
            reply_markup=markup
        )

bot.polling()
