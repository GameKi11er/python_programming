# Лабораторная работа №17
# Вариант 16. Аптека — Telegram-бот (telebot / pyTelegramBotAPI)
#
# Если токена нет — запускается DEMO-режим (без Telegram)
#
# Установка:
#   pip install pyTelegramBotAPI
#
# Запуск с токеном:
#   set BOT_TOKEN=123456:ABC-DEF...   (Windows)
#   export BOT_TOKEN=123456:ABC-DEF... (Linux/Mac)
#   python lab17_variant16_telegram_pharmacy_bot.py

import os
import telebot
from telebot import types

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


# ---------- telebot ----------
def run_bot(token: str):
    bot = telebot.TeleBot(token)

    # Клавиатура
    def main_keyboard():
        kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
        kb.row("Каталог", "Поиск")
        kb.row("Обезболивающие", "Мои заказы")
        return kb

    @bot.message_handler(commands=["start", "help"])
    def cmd_start(message):
        bot.send_message(
            message.chat.id,
            "Аптека-бот.\n"
            "Каталог — список\n"
            "Поиск — напишите: поиск парацетамол\n"
            "Заказ — напишите: заказ 1 2  (id и количество)",
            reply_markup=main_keyboard(),
        )

    @bot.message_handler(func=lambda m: m.text == "Каталог")
    def catalog(message):
        lines = [
            f"{m['id']}. {m['name']} — {m['price']} руб. (ост. {m['qty']})"
            for m in MEDICINES
        ]
        bot.send_message(message.chat.id, "Каталог:\n" + "\n".join(lines))

    @bot.message_handler(func=lambda m: m.text == "Обезболивающие")
    def cat_filter(message):
        found = filter_category("обезболивающие")
        if not found:
            bot.send_message(message.chat.id, "Пусто")
            return
        lines = [f"{m['name']} — {m['price']}" for m in found]
        bot.send_message(message.chat.id, "Обезболивающие:\n" + "\n".join(lines))

    @bot.message_handler(func=lambda m: m.text == "Поиск")
    def search_hint(message):
        bot.send_message(message.chat.id, "Напишите: поиск <название>")

    @bot.message_handler(func=lambda m: m.text and m.text.lower().startswith("поиск "))
    def do_search(message):
        q = message.text[6:].strip()
        found = search(q)
        if not found:
            bot.send_message(message.chat.id, "Ничего не найдено")
            return
        lines = [f"{m['id']}. {m['name']} — {m['price']}" for m in found]
        bot.send_message(message.chat.id, "\n".join(lines))

    @bot.message_handler(func=lambda m: m.text and m.text.lower().startswith("заказ "))
    def do_order(message):
        parts = message.text.split()
        if len(parts) < 3:
            bot.send_message(message.chat.id, "Формат: заказ <id> <количество>")
            return
        try:
            mid = int(parts[1])
            cnt = int(parts[2])
        except ValueError:
            bot.send_message(message.chat.id, "id и количество должны быть числами")
            return
        ok, msg = make_order(message.from_user.id, mid, cnt)
        bot.send_message(message.chat.id, msg)

    @bot.message_handler(func=lambda m: m.text == "Мои заказы")
    def my_orders(message):
        mine = [o for o in orders if o["user_id"] == message.from_user.id]
        if not mine:
            bot.send_message(message.chat.id, "Заказов пока нет")
            return
        lines = [f"{o['count']} × {o['medicine']}" for o in mine]
        bot.send_message(message.chat.id, "Ваши заказы:\n" + "\n".join(lines))

    print("Бот запущен. Ctrl+C — стоп")
    bot.infinity_polling(skip_pending=True)


def main():
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        demo_mode()
        return
    run_bot(token)


if __name__ == "__main__":
    main()
