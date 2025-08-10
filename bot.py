import telebot
from telebot import types
import json
import os

# Читаем токен и ID из переменных окружения (Railway Variables)
TOKEN = os.environ.get("8456173822:AAHCgnCyiVnS1Q3Vk_ikh-yP5OQzgDl2VV8")
ADMIN_ID = int(os.environ.get("8230542629"))
DATA_FILE = "balances.json"

bot = telebot.TeleBot(TOKEN)

# Загружаем баланс
def load_balances():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

# Сохраняем баланс
def save_balances(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

balances = load_balances()

# Главное меню
def main_menu(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("💰 Баланс звёзд", "💳 Вывести звёзды")
    markup.row("❓ FAQ")
    bot.send_message(chat_id, "Выберите нужный раздел:", reply_markup=markup)

# Старт
@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        "Добро пожаловать в Send Things!\n"
        "Наш бот поможет отправить что угодно без комиссии.\n\n"
        "Примечание: писать поддержке по другим функциям."
    )
    main_menu(message.chat.id)

# Баланс
@bot.message_handler(func=lambda m: m.text == "💰 Баланс звёзд")
def balance(message):
    user_id = str(message.from_user.id)
    bal = balances.get(user_id, 0)
    bot.send_message(message.chat.id, f"Ваш баланс: {bal} ⭐")

# Вывод
@bot.message_handler(func=lambda m: m.text == "💳 Вывести звёзды")
def withdraw(message):
    bot.send_message(message.chat.id, "Для вывода звёзд свяжитесь с поддержкой.")

# FAQ
@bot.message_handler(func=lambda m: m.text == "❓ FAQ")
def faq(message):
    bot.send_message(message.chat.id, "Здесь будут часто задаваемые вопросы.")

# Добавить звёзды (админ)
@bot.message_handler(commands=["addstars"])
def addstars(message):
    if message.from_user.id != ADMIN_ID:
        bot.send_message(message.chat.id, "⛔ У вас нет прав.")
        return
    try:
        amount = int(message.text.split()[1])
    except (IndexError, ValueError):
        bot.send_message(message.chat.id, "Используйте: /addstars <число> (ответом на сообщение)")
        return
    if not message.reply_to_message:
        bot.send_message(message.chat.id, "Ответьте на сообщение пользователя, которому хотите добавить звёзды.")
        return
    uid = str(message.reply_to_message.from_user.id)
    balances[uid] = balances.get(uid, 0) + amount
    save_balances(balances)
    bot.send_message(message.chat.id, f"✅ Добавлено {amount} ⭐ пользователю.")

bot.infinity_polling()
