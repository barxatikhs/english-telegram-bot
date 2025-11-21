import asyncio
import json
import random
from datetime import datetime, timedelta

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

import gspread
from oauth2client.service_account import ServiceAccountCredentials

import os 
from apscheduler.schedulers.asyncio import AsyncIOScheduler

TOKEN = os.environ.get('BOT_TOKEN')  # Токен бота
ADMIN_ID = os.environ.get('ADMIN_ID')  # Твой ID в телеграме
SHEET_NAME = os.environ.get('SHEET_NAME', 'BOT_FOR_ENGLISH')  # Название таблицы

# А этот блок вставь вместо старого:
scope = ["https://spreadsheets.google.com/feeds",'https://www.googleapis.com/auth/drive']
# Получаем JSON-строку из переменной окружения
credential_json = os.environ.get('GOOGLE_CREDS_JSON')
# Преобразуем строку обратно в словарь с данными аккаунта
credential_dict = json.loads(credential_json)
# Создаем credentials из словаря
creds = ServiceAccountCredentials.from_json_keyfile_dict(credential_dict, scope)

client = gspread.authorize(creds)
sheet = client.open(config.SHEET_NAME).sheet1

question_templates = [
    "Как по-английски будет {translation}?",
    "Переведи на английский: {translation}",
    "Чтобы сказать по-английски '{translation}', нужно слово?",
    "Как сказать на английском '{translation}'?"
]

student_chat_ids = set()

def get_words_for_today(chat_id):
    today = datetime.today().date()
    all_words = sheet.get_all_records()
    words_to_send = []

    for w in all_words:
        # фильтр по конкретному ученику
        if str(w.get('Student')) != str(chat_id):
            continue

        date_added = datetime.strptime(w['DateAdded'], "%Y-%m-%d").date()
        category = w.get('Category', 'important')

        # интервалы повторений
        intervals = [1, 3, 7] if category == "urgent" else [4, 7, 14]

        for i in intervals:
            if date_added + timedelta(days=i) == today:
                words_to_send.append(w)
                break

    return words_to_send

async def send_words_to_student(application, chat_id):
    words = get_words_for_today(chat_id)
    for w in words:
        template = random.choice(question_templates)
        question = template.format(translation=w['Translation'])
        await application.bot.send_message(chat_id=chat_id, text=question)

async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = update.message.text
    student = update.message.from_user.first_name
    chat_id = update.message.chat_id

    # Добавляем нового ученика в список для рассылки
    if chat_id not in student_chat_ids:
        student_chat_ids.add(chat_id)

    # Пересылаем ответ админу
    await context.bot.send_message(
        chat_id=config.ADMIN_ID,
        text=f"{student} ({chat_id}) ответил: {answer}"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    student_chat_ids.add(chat_id)
    await update.message.reply_text("Привет! Я бот для повторения слов 💬\nТы будешь получать слова для повторения автоматически.")
    
def main():
    app = Application.builder().token(config.TOKEN).build()

    # Обработчики команд и сообщений
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer))

    # Планировщик ежедневной рассылки
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        lambda: [asyncio.create_task(send_words_to_student(app, cid)) for cid in student_chat_ids],
        'interval', hours=24
    )
    scheduler.start()

    app.run_polling()

if __name__ == "__main__":
    main()

print("Настюшка крутышка")
print("Мы воюем с гитхабом на винде")