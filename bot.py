import asyncio
import logging
import os
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ChatPermissions, Message
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    print("Ошибка: BOT_TOKEN не найден в .env файле")
    exit(1)

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Хранилище для варнов (в реальном бою используй БД)
warns = {}

@dp.message(Command("help"))
async def help_cmd(message: Message):
    text = (
        "👋 RootExe — бот для автоматизации твоих личных чатов.\n\n"
        ".mute N — мут на N минут\n"
        ".unmute — снять мут\n"
        ".spam текст N — отправить текст N раз (до 30)\n"
        ".txt текст — анимация текста\n"
        ".info — данные собеседника\n"
        ".warn N — счётчик предупреждений, мут после N\n"
        ".unwarn — снять варн\n"
        ".help — все команды"
    )
    await message.answer(text)

@dp.message(Command("mute"))
async def mute_cmd(message: Message):
    if not message.reply_to_message:
        await message.answer("❌ Ответь на сообщение пользователя")
        return
    try:
        minutes = int(message.text.split()[1])
    except:
        await message.answer("❌ Использование: .mute 5 (минут)")
        return
    
    user = message.reply_to_message.from_user
    until_date = datetime.now() + timedelta(minutes=minutes)
    
    try:
        await bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=until_date
        )
        await message.answer(f"✅ {user.full_name} замучен на {minutes} мин.")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")

@dp.message(Command("unmute"))
async def unmute_cmd(message: Message):
    if not message.reply_to_message:
        await message.answer("❌ Ответь на сообщение пользователя")
        return
    user = message.reply_to_message.from_user
    try:
        await bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            permissions=ChatPermissions(can_send_messages=True)
        )
        await message.answer(f"✅ Мут снят с {user.full_name}")
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")

@dp.message(Command("warn"))
async def warn_cmd(message: Message):
    if not message.reply_to_message:
        await message.answer("❌ Ответь на сообщение пользователя")
        return
    user = message.reply_to_message.from_user
    try:
        limit = int(message.text.split()[1])
    except:
        limit = 3
    
    warns[user.id] = warns.get(user.id, 0) + 1
    current_warns = warns[user.id]
    await message.answer(f"⚠️ {user.full_name} получил предупреждение ({current_warns}/{limit})")
    
    if current_warns >= limit:
        await bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=user.id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=datetime.now() + timedelta(hours=24)
        )
        await message.answer(f"🚫 {user.full_name} замучен на 24 часа за {limit} варнов")

@dp.message(Command("unwarn"))
async def unwarn_cmd(message: Message):
    if not message.reply_to_message:
        await message.answer("❌ Ответь на сообщение пользователя")
        return
    user = message.reply_to_message.from_user
    if user.id in warns and warns[user.id] > 0:
        warns[user.id] -= 1
        await message.answer(f"✅ Снят варн у {user.full_name}. Осталось: {warns[user.id]}")
    else:
        await message.answer(f"ℹ️ У {user.full_name} нет варнов")

@dp.message(Command("spam"))
async def spam_cmd(message: Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("❌ Использование: .spam текст 5")
        return
    try:
        count = int(parts[2])
        if count > 30:
            count = 30
    except:
        count = 5
    text = parts[1]
    for i in range(count):
        await message.answer(text)

@dp.message(Command("info"))
async def info_cmd(message: Message):
    target = message.reply_to_message.from_user if message.reply_to_message else message.from_user
    info = (
        f"👤 {target.full_name}\n"
        f"🆔 {target.id}\n"
        f"👀 @{target.username or 'нет'}\n"
        f"📱 ID чата: {message.chat.id}"
    )
    await message.answer(info)

@dp.message(Command("txt"))
async def txt_anim_cmd(message: Message):
    text = message.text.replace(".txt ", "").strip()
    if not text:
        await message.answer("❌ Напиши текст после команды")
        return
    for char in text:
        await message.answer(char)
        await asyncio.sleep(0.5)

@dp.message(F.new_chat_members)
async def welcome_new(message: Message):
    for user in message.new_chat_members:
        if user.id == bot.id:
            await message.answer("👋 RootExe активирован! Используй .help")
        else:
            await message.answer(f"👋 Добро пожаловать, {user.full_name}!")

async def main():
    logging.basicConfig(level=logging.INFO)
    print("🤖 Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
