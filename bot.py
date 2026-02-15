# bot.py

import asyncio
import aiosqlite
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "7670092286:AAEfdxklutexCZi9Ms6W93kaXng8vd3dXJI"
CHANNELS = ["@eeseAeZTToJkNjRi", "@vh_Fp-maxWw0MDUy"]
ADMIN_ID = 7670092286

bot = Bot(token=TOKEN)
dp = Dispatcher()

DB = "database.db"

async def init_db():
    async with aiosqlite.connect(DB) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS files (
                file_key TEXT PRIMARY KEY,
                file_id TEXT
            )
        """)
        await db.commit()

async def check_sub(user_id):
    for channel in CHANNELS:
        try:
            member = await bot.get_chat_member(channel, user_id)
            if member.status == "left":
                return False
        except:
            return False
    return True

def is_admin(user_id):
    return user_id == ADMIN_ID

async def add_file(file_key, file_id):
    async with aiosqlite.connect(DB) as db:
        await db.execute(
            "INSERT OR REPLACE INTO files(file_key, file_id) VALUES(?, ?)",
            (file_key, file_id)
        )
        await db.commit()

async def get_file(file_key):
    async with aiosqlite.connect(DB) as db:
        cursor = await db.execute(
            "SELECT file_id FROM files WHERE file_key=?", (file_key,)
        )
        result = cursor.fetchone()
        if result:
            return result[0]
        return None

@dp.message(CommandStart())
async def start(message: types.Message):
    args = message.text.split()
    if not await check_sub(message.from_user.id):
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Obuna bo‘lish", url=f"https://t.me/{CHANNELS[0][1:]}")],
            [InlineKeyboardButton(text="Tekshirish", callback_data="check_sub")]
        ])
        await message.answer("Avval kanallarga obuna bo‘ling!", reply_markup=keyboard)
        return
    if len(args) > 1:
        file_key = args[1]
        file_id = await get_file(file_key)
        if file_id:
            await message.answer_document(file_id)
        else:
            await message.answer("Bunday fayl topilmadi!")
    else:
        await message.answer("Salom! Faylni olish uchun maxsus linkni ishlating.")

@dp.callback_query(lambda c: c.data == "check_sub")
async def check_callback(query: types.CallbackQuery):
    if await check_sub(query.from_user.id):
        await query.message.edit_text("Endi faylni olishingiz mumkin!")
    else:
        await query.answer("Hali obuna bo‘lmadingiz!", show_alert=True)

@dp.message(Command("add"))
async def admin_add(message: types.Message):
    if not is_admin(message.from_user.id):
        await message.reply("Siz admin emassiz!")
        return
    if not message.reply_to_message or not message.reply_to_message.document:
        await message.reply(
            "Fayl qo‘shish uchun botga fayl yuboring va unga javob tarzida "
            "/add file_key yozing."
        )
        return
    file_key = message.get_args()
    file_id = message.reply_to_message.document.file_id
    if not file_key:
        await message.reply("Fayl uchun kalit yozing: /add file_key")
        return
    await add_file(file_key, file_id)
    await message.reply(f"Fayl qo‘shildi! Kalit: {file_key}")

async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())