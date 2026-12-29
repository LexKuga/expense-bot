import asyncio
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

import db

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise SystemExit("Нет BOT_TOKEN. Создай .env со строкой BOT_TOKEN=твой_токен")

bot = Bot(token=TOKEN)
dp = Dispatcher()

def fmt(amount: float) -> str:
    return f"{amount:,.2f}".replace(",", " ") + " ₽"

@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот учёта расходов.\n\n"
        "Записать трату: категория сумма\n"
        "Пример: кофе 150\n\n"
        "/stats — траты за месяц\n"
        "/history — последние 10 записей\n"
        "/delete 12 — удалить запись №12\n"
        "/help — справка"
    )

@dp.message(Command("help"))
async def cmd_help(message: Message):
    await cmd_start(message)

@dp.message(Command("stats"))
async def cmd_stats(message: Message):
    rows = db.month_stats(message.from_user.id)
    if not rows:
        await message.answer("Пока пусто. Напиши, например: кофе 150")
        return
    lines = ["📊 Траты за текущий месяц:"]
    total = 0.0
    for category, s, cnt in rows:
        total += s
        lines.append(f"{category} — {fmt(s)} ({cnt})")
    lines.append(f"\nИтого: {fmt(total)}")
    await message.answer("\n".join(lines))

@dp.message(Command("history"))
async def cmd_history(message: Message):
    rows = db.history(message.from_user.id)
    if not rows:
        await message.answer("Записей пока нет.")
        return
    lines = [f"#{i} · {cat} · {fmt(a)} · {ts[:16]}" for i, cat, a, ts in rows]
    await message.answer("\n".join(lines))

@dp.message(Command("delete"))
async def cmd_delete(message: Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip().isdigit():
        await message.answer("Формат: /delete 12 (номер смотри в /history)")
        return
    expense_id = int(parts[1])
    if db.delete_expense(message.from_user.id, expense_id):
        await message.answer(f"🗑 Удалил запись #{expense_id}")
    else:
        await message.answer(f"Запись #{expense_id} не найдена (или она не твоя)")

@dp.message(F.text)
async def add_expense(message: Message):
    parts = message.text.rsplit(maxsplit=1)
    if len(parts) != 2:
        await message.answer("Формат: категория сумма. Пример: кофе 150")
        return
    category, raw = parts[0].strip(), parts[1].replace(",", ".")
    try:
        amount = float(raw)
    except ValueError:
        await message.answer(f"«{parts[1]}» не похоже на число. Пример: кофе 150")
        return
    if amount <= 0:
        await message.answer("Сумма должна быть больше нуля.")
        return
    expense_id = db.add_expense(message.from_user.id, category, amount)
    await message.answer(f"✅ Записал #{expense_id}: {category} — {fmt(amount)}")

@dp.message()
async def fallback(message: Message):
    await message.answer("Понимаю только текст. Пример: кофе 150, или /help")

async def main():
    db.init_db()
    print("Бот запущен. Ctrl+C — остановить.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())