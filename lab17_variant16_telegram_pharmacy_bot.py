# Лабораторная работа №17
# Вариант 16. Аптека — Telegram-бот (aiogram 3)
#
#
# Если токена нет — запускается DEMO-режим (без Telegram)

import os
import asyncio

# ---------- «база» лекарств ----------
MEDICINES = [
    {"id": 1, "name": "Парацетамол", "category": "обезболивающие", "price": 85.0, "qty": 50},
    {"id": 2, "name": "Ибупрофен", "category": "обезболивающие", "price": 120.0, "qty": 30},
    {"id": 3, "name": "Амбробене", "category": "от кашля", "price": 220.0, "qty": 15},
    {"id": 4, "name": "Аспирин", "category": "обезболивающие", "price": 95.0, "qty": 40},
]

orders = []  # простые заказы в памяти


def search(query: str):
    q = query.lower()
    return [m for m in MEDICINES if q in m["name"].lower()]


def filter_category(cat: str):
    return [m for m in MEDICINES if m["category"].lower() == cat.lower()]


def make_order(user_id: int, medicine_id: int, count: int):
    for m in MEDICINES:
        if m["id"] == medicine_id:
            if m["qty"] < count:
                return False, "Недостаточно на складе"
            m["qty"] -= count
            orders.append({"user_id": user_id, "medicine": m["name"], "count": count})
            return True, f"Заказ: {count} × {m['name']}. Остаток: {m['qty']}"
    return False, "Лекарство не найдено"


# ---------- DEMO без Telegram ----------
def demo_mode():
    print("=== DEMO-режим (без токена Telegram) ===")
    print("Каталог:")
    for m in MEDICINES:
        print(f"  {m['id']}. {m['name']} [{m['category']}] — {m['price']} руб., ост. {m['qty']}")
    print("\nПоиск «пара»:")
    for m in search("пара"):
        print(f"  {m['name']}")
    print("\nФильтр «обезболивающие»:")
    for m in filter_category("обезболивающие"):
        print(f"  {m['name']}")
    ok, msg = make_order(1, 1, 2)
    print(f"\nЗаказ: {msg}")
    print("Готово. Для реального бота задайте BOT_TOKEN.")


# ---------- aiogram 3 ----------
async def run_bot(token: str):
    from aiogram import Bot, Dispatcher, F
    from aiogram.filters import Command
    from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

    bot = Bot(token=token)
    dp = Dispatcher()

    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Каталог"), KeyboardButton(text="Поиск")],
            [KeyboardButton(text="Обезболивающие"), KeyboardButton(text="Мои заказы")],
        ],
        resize_keyboard=True,
    )

    @dp.message(Command("start"))
    async def cmd_start(message: Message):
        await message.answer(
            "Аптека-бот.\n"
            "Каталог — список\n"
            "Поиск — напишите: поиск парацетамол\n"
            "Заказ — напишите: заказ 1 2  (id и количество)",
            reply_markup=menu,
        )

    @dp.message(F.text == "Каталог")
    async def catalog(message: Message):
        lines = [f"{m['id']}. {m['name']} — {m['price']} руб. (ост. {m['qty']})" for m in MEDICINES]
        await message.answer("Каталог:\n" + "\n".join(lines))

    @dp.message(F.text == "Обезболивающие")
    async def cat_filter(message: Message):
        found = filter_category("обезболивающие")
        lines = [f"{m['name']} — {m['price']}" for m in found]
        await message.answer("Обезболивающие:\n" + "\n".join(lines) if lines else "Пусто")

    @dp.message(F.text == "Поиск")
    async def search_hint(message: Message):
        await message.answer("Напишите: поиск <название>")

    @dp.message(F.text.startswith("поиск "))
    async def do_search(message: Message):
        q = message.text[6:].strip()
        found = search(q)
        if not found:
            await message.answer("Ничего не найдено")
            return
        lines = [f"{m['id']}. {m['name']} — {m['price']}" for m in found]
        await message.answer("\n".join(lines))

    @dp.message(F.text.startswith("заказ "))
    async def do_order(message: Message):
        parts = message.text.split()
        if len(parts) < 3:
            await message.answer("Формат: заказ <id> <количество>")
            return
        try:
            mid = int(parts[1])
            cnt = int(parts[2])
        except ValueError:
            await message.answer("id и количество должны быть числами")
            return
        ok, msg = make_order(message.from_user.id, mid, cnt)
        await message.answer(msg)

    @dp.message(F.text == "Мои заказы")
    async def my_orders(message: Message):
        mine = [o for o in orders if o["user_id"] == message.from_user.id]
        if not mine:
            await message.answer("Заказов пока нет")
            return
        lines = [f"{o['count']} × {o['medicine']}" for o in mine]
        await message.answer("Ваши заказы:\n" + "\n".join(lines))

    print("Бот запущен. Ctrl+C — стоп")
    await dp.start_polling(bot)


def main():
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        demo_mode()
        return
    asyncio.run(run_bot(token))


if __name__ == "__main__":
    main()
