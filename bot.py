import asyncio
import sqlite3
from datetime import datetime
from aiogram import Bot, Dispatcher
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command

TOKEN = "8307864724:AAE4jVnpDzhQsuMArsnnpIvMMygWdZ_SJC0"
ADMIN_ID = 6434677433

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ===== DATABASE =====
conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS teachers (user_id INTEGER PRIMARY KEY, name TEXT)")
cursor.execute("CREATE TABLE IF NOT EXISTS schedules (user_id INTEGER, schedule TEXT)")
conn.commit()

# ===== MENUS =====
user_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📝 Ro‘yxatdan o‘tish")],
        [KeyboardButton(text="👤 Profil")],
        [KeyboardButton(text="📅 Jadvalni kiritish")],
        [KeyboardButton(text="📖 Mening jadvalim")]
    ],
    resize_keyboard=True
)

admin_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👥 O‘qituvchilar ro‘yxati")],
        [KeyboardButton(text="🗑 O‘qituvchini o‘chirish")],
        [KeyboardButton(text="📋 Barcha jadvallar")]
    ],
    resize_keyboard=True
)

# ===== START =====
@dp.message(Command("start"))
async def start_handler(message: Message):
    if message.from_user.id == ADMIN_ID:
        await message.answer("👑 Admin panelga xush kelibsiz", reply_markup=admin_menu)
    else:
        await message.answer("Assalomu alaykum! 👋", reply_markup=user_menu)

# ===== REGISTER =====
@dp.message(lambda m: m.text == "📝 Ro‘yxatdan o‘tish")
async def register(message: Message):
    cursor.execute("INSERT OR IGNORE INTO teachers VALUES (?,?)",
                   (message.from_user.id, message.from_user.full_name))
    conn.commit()
    await message.answer("✅ Ro‘yxatdan o‘tdingiz!")

# ===== PROFILE =====
@dp.message(lambda m: m.text == "👤 Profil")
async def profile(message: Message):
    cursor.execute("SELECT name FROM teachers WHERE user_id=?",(message.from_user.id,))
    r = cursor.fetchone()
    if r:
        await message.answer(f"👤 Ism: {r[0]}")
    else:
        await message.answer("❗ Avval ro‘yxatdan o‘ting.")

# ===== ASK SCHEDULE =====
@dp.message(lambda m: m.text == "📅 Jadvalni kiritish")
async def ask_schedule(message: Message):
    await message.answer("Jadvalni yuboring:\n08:00 - 8A Matematika")

# ===== SAVE SCHEDULE =====
@dp.message(lambda m: ":" in m.text and "-" in m.text)
async def save_schedule(message: Message):
    cursor.execute("DELETE FROM schedules WHERE user_id=?",(message.from_user.id,))
    cursor.execute("INSERT INTO schedules VALUES (?,?)",
                   (message.from_user.id, message.text))
    conn.commit()
    await message.answer("✅ Jadval saqlandi!")

# ===== SHOW SCHEDULE =====
@dp.message(lambda m: m.text == "📖 Mening jadvalim")
async def my_schedule(message: Message):
    cursor.execute("SELECT schedule FROM schedules WHERE user_id=?",(message.from_user.id,))
    r = cursor.fetchone()
    if r:
        await message.answer(r[0])
    else:
        await message.answer("❗ Jadval yo‘q.")

# ===== ADMIN: O‘QITUVCHILAR =====
@dp.message(lambda m: m.text == "👥 O‘qituvchilar ro‘yxati")
async def teachers_list(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    cursor.execute("SELECT user_id, name FROM teachers")
    rows = cursor.fetchall()
    text = "👥 O‘qituvchilar:\n\n"
    for r in rows:
        text += f"{r[1]} — {r[0]}\n"
    await message.answer(text)

# ===== ADMIN: BARCHA JADVAL =====
@dp.message(lambda m: m.text == "📋 Barcha jadvallar")
async def all_schedules(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    cursor.execute("SELECT user_id, schedule FROM schedules")
    rows = cursor.fetchall()
    text = "📋 Jadvallar:\n\n"
    for r in rows:
        text += f"{r[0]}:\n{r[1]}\n\n"
    await message.answer(text)

# ===== ADMIN: DELETE TEACHER =====
@dp.message(lambda m: m.text == "🗑 O‘qituvchini o‘chirish")
async def delete_teacher_info(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("O‘chiriladigan o‘qituvchi ID sini yuboring.")

@dp.message(lambda m: m.text.isdigit())
async def delete_teacher(message: Message):
    if message.from_user.id != ADMIN_ID:
        return
    uid = int(message.text)
    cursor.execute("DELETE FROM teachers WHERE user_id=?",(uid,))
    cursor.execute("DELETE FROM schedules WHERE user_id=?",(uid,))
    conn.commit()
    await message.answer("🗑 O‘qituvchi o‘chirildi.")

# ===== AUTO REMINDER =====
async def reminder_loop():
    while True:
        now = datetime.now().strftime("%H:%M")
        cursor.execute("SELECT user_id, schedule FROM schedules")
        rows = cursor.fetchall()
        for user_id, schedule in rows:
            for line in schedule.split("\n"):
                if line.startswith(now):
                    await bot.send_message(user_id, f"🔔 Dars vaqti:\n{line}")
        await asyncio.sleep(60)

# ===== RUN =====
async def main():
    asyncio.create_task(reminder_loop())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
