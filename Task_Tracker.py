import telebot
from telebot import types
from datetime import datetime

bot = telebot.TeleBot("token")

tasks = {}  # {chat_id: [(category, datetime, text, done)]}
completed_tasks = {}  # Для отметки выполненных задач


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Привет! Я бот задачник. Напиши /help для списка команд."
    )


@bot.message_handler(commands=['help'])
def help_command(message):
    bot.send_message(
        message.chat.id,
        "🛠 Команды: \n"
        "• /start — знакомство\n"
        "• /help — список команд\n"
        "• /tasks — список всех задач\n\n"
        "Пример добавления задачи:\n"
        "Аналитика, 2025/09/18 13:30, Проверить код"
    )


def add_task(chat_id, category, date_str, text):
    try:
        task_time = datetime.strptime(date_str, "%Y/%m/%d %H:%M")
        if chat_id not in tasks:
            tasks[chat_id] = []
        tasks[chat_id].append((category, task_time, text, False))
        bot.send_message(
            chat_id,
            f"✅ Задача добавлена: '{text}' в категории '{category}' c дедлайном: {task_time.strftime('%Y/%m/%d %H:%M')}"
        )
    except ValueError:
        bot.send_message(
            chat_id, "❌ Неверный формат. Используйте: Категория, YYYY/MM/DD HH:MM, текст задачи")


@bot.message_handler(commands=['tasks'])
def show_tasks(message):
    chat_id = message.chat.id
    if chat_id not in tasks or not tasks[chat_id]:
        bot.send_message(chat_id, "Задачи отсутствуют.")
        return

    text = "Твои задачи:\n\n"
    for i, (category, dt, task_text, done) in enumerate(tasks[chat_id], start=1):
        status = " ✅" if done else ""
        text += f"{i}. {category} - дедлайн {dt.strftime('%Y/%m/%d %H:%M')}{status}.\n{task_text}\n\n"

    bot.send_message(chat_id, text)

    markup = types.InlineKeyboardMarkup()
    btn_yes = types.InlineKeyboardButton("Да", callback_data="mark_done")
    btn_no = types.InlineKeyboardButton("Нет", callback_data="mark_no")
    markup.add(btn_yes, btn_no)

    bot.send_message(
        chat_id, "Хотите отметить какую-то задачу выполненной?", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    chat_id = call.message.chat.id
    if call.data == "mark_done":
        bot.send_message(
            chat_id, "Введите номер задачи, которую хотите отметить выполненной:")
        completed_tasks[chat_id] = True
    elif call.data == "mark_no":
        bot.send_message(chat_id, "Хорошо, задачи не будут изменены.")


@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id

    if completed_tasks.get(chat_id):
        try:
            num = int(message.text)
            if 1 <= num <= len(tasks[chat_id]):
                task = tasks[chat_id][num - 1]
                tasks[chat_id][num - 1] = (task[0], task[1], task[2], True)
                bot.send_message(
                    chat_id, f"✅ Задача №{num} отмечена как выполненная.")
            else:
                bot.send_message(chat_id, "❌ Неверный номер задачи.")
        except ValueError:
            bot.send_message(chat_id, "❌ Введите корректный номер задачи.")
        completed_tasks[chat_id] = False
        return

    try:
        category, date_str, task_text = message.text.split(",", 2)
        add_task(chat_id, category.strip(),
                 date_str.strip(), task_text.strip())
    except ValueError:
        bot.send_message(
            chat_id, "❌ Неверный формат. Используй: Категория, YYYY/MM/DD HH:MM, Текст задачи")


bot.infinity_polling(none_stop=True)
