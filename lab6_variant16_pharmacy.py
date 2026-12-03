# Лабораторная работа №6
# Вариант 16. Аптека
# Декораторы, dataclass, Enum, контекстные менеджеры


from dataclasses import dataclass
from enum import Enum
from functools import wraps
from contextlib import contextmanager
from datetime import date


# ---------- Enum ----------
class BatchStatus(Enum):
    AVAILABLE = "доступна"
    EMPTY = "закончилась"
    EXPIRED = "просрочена"
    BLOCKED = "заблокирована"


# ---------- dataclass ----------
@dataclass
class Medicine:
    name: str
    manufacturer: str
    price: float
    quantity: int


@dataclass
class Batch:
    medicine_name: str
    batch_number: str
    expire_date: date
    quantity: int
    status: BatchStatus


# ---------- простой декоратор ----------
def log_call(func):
    """Декоратор: пишет, что функция вызвана"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Вызов функции: {func.__name__}")
        result = func(*args, **kwargs)
        print(f"[LOG] Функция {func.__name__} завершилась")
        return result
    return wrapper


# ---------- декоратор с параметром ----------
def require_positive(param_name):
    """Проверяет, что аргумент > 0"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # для простоты берём первый числовой аргумент после self (если есть)
            value = None
            if len(args) >= 2:
                value = args[1]
            if value is not None and value <= 0:
                print(f"Ошибка: {param_name} должно быть > 0")
                return None
            return func(*args, **kwargs)
        return wrapper
    return decorator


# ---------- контекстный менеджер ----------
@contextmanager
def open_pharmacy_session(name):
    """Контекстный менеджер: открытие/закрытие сессии аптеки"""
    print(f"--- Сессия «{name}» открыта ---")
    try:
        yield name
    finally:
        print(f"--- Сессия «{name}» закрыта ---")


# ---------- сервис ----------
class PharmacyService:
    def __init__(self):
        self.medicines = []
        self.batches = []

    @log_call
    def add_medicine(self, name: str, manufacturer: str, price: float, quantity: int):
        med = Medicine(name, manufacturer, price, quantity)
        self.medicines.append(med)
        print(f"Добавлен препарат: {med}")

    @log_call
    @require_positive("quantity")
    def add_batch(self, medicine_name: str, batch_number: str, expire: date, quantity: int):
        status = BatchStatus.AVAILABLE
        if expire < date.today():
            status = BatchStatus.EXPIRED
        batch = Batch(medicine_name, batch_number, expire, quantity, status)
        self.batches.append(batch)
        print(f"Добавлена партия: {batch}")

    def low_stock(self, limit: int = 10):
        """Препараты с низким остатком"""
        result = []
        for m in self.medicines:
            if m.quantity < limit:
                result.append(m)
        return result

    def expired_batches(self):
        """Просроченные партии"""
        result = []
        for b in self.batches:
            if b.status == BatchStatus.EXPIRED:
                result.append(b)
        return result


def main():
    print("=== Аптека (лаб. 6) ===\n")

    service = PharmacyService()

    with open_pharmacy_session("Утренняя смена"):
        service.add_medicine("Парацетамол", "Фармстандарт", 85.0, 50)
        service.add_medicine("Ибупрофен", "Биосинтез", 120.0, 5)
        service.add_medicine("Аспирин", "Байер", 95.0, 30)

        service.add_batch("Парацетамол", "B001", date(2027, 5, 1), 100)
        service.add_batch("Ибупрофен", "B002", date(2024, 1, 1), 20)  # просрочена
        service.add_batch("Аспирин", "B003", date(2026, 12, 31), 0)

        # проверка декоратора с параметром
        print("\nПопытка добавить партию с quantity=0:")
        service.add_batch("Тест", "B999", date(2028, 1, 1), 0)

    print("\n--- Препараты с низким остатком (< 10) ---")
    for m in service.low_stock(10):
        print(f"  {m.name}: {m.quantity} шт.")

    print("\n--- Просроченные партии ---")
    for b in service.expired_batches():
        print(f"  {b.medicine_name} ({b.batch_number}): {b.status.value}")

    print("\nСтатусы Enum:")
    for st in BatchStatus:
        print(f"  {st.name} = {st.value}")


if __name__ == "__main__":
    main()
