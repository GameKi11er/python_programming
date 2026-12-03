# Лабораторная работа №7
# Вариант 16. Аптека
# Принципы SOLID

from abc import ABC, abstractmethod
from datetime import date


# ---------- S — Single Responsibility ----------
# Каждый класс делает одну вещь

class Medicine:
    """Только данные о препарате"""
    def __init__(self, name, price, quantity):
        self.name = name
        self.price = price
        self.quantity = quantity


class SaleCalculator:
    """Только считает стоимость продажи"""
    def calculate(self, medicine, count):
        return medicine.price * count


class StockChecker:
    """Только проверяет остаток"""
    def has_enough(self, medicine, count):
        return medicine.quantity >= count


# ---------- O — Open/Closed ----------
# Можно добавлять новые типы оплаты, не меняя старый код

class PaymentMethod(ABC):
    @abstractmethod
    def pay(self, amount):
        pass


class CashPayment(PaymentMethod):
    def pay(self, amount):
        print(f"Оплата наличными: {amount:.2f} руб.")
        return True


class CardPayment(PaymentMethod):
    def pay(self, amount):
        print(f"Оплата картой: {amount:.2f} руб.")
        return True


# ---------- L — Liskov Substitution ----------
# Подклассы можно подставлять вместо базового

class Product(ABC):
    def __init__(self, name, price):
        self.name = name
        self.price = price

    @abstractmethod
    def get_info(self):
        pass


class Tablet(Product):
    def __init__(self, name, price, dosage):
        super().__init__(name, price)
        self.dosage = dosage

    def get_info(self):
        return f"Таблетки «{self.name}», {self.dosage}, цена {self.price}"


class Syrup(Product):
    def __init__(self, name, price, volume_ml):
        super().__init__(name, price)
        self.volume_ml = volume_ml

    def get_info(self):
        return f"Сироп «{self.name}», {self.volume_ml} мл, цена {self.price}"


# ---------- I — Interface Segregation ----------
# Маленькие интерфейсы вместо одного большого

class Sellable(ABC):
    @abstractmethod
    def sell(self, count):
        pass


class Expirable(ABC):
    @abstractmethod
    def is_expired(self):
        pass


class PharmacyItem(Sellable, Expirable):
    def __init__(self, name, quantity, expire_date):
        self.name = name
        self.quantity = quantity
        self.expire_date = expire_date

    def sell(self, count):
        if self.quantity < count:
            print(f"Недостаточно «{self.name}»")
            return False
        self.quantity = self.quantity - count
        print(f"Продано {count} шт. «{self.name}». Остаток: {self.quantity}")
        return True

    def is_expired(self):
        return self.expire_date < date.today()


# ---------- D — Dependency Inversion ----------
# Зависим от абстракции, а не от конкретного класса

class Notifier(ABC):
    @abstractmethod
    def notify(self, message):
        pass


class ConsoleNotifier(Notifier):
    def notify(self, message):
        print(f"[Уведомление] {message}")


class SaleService:
    """Сервис продажи зависит от абстракций"""
    def __init__(self, calculator, stock_checker, payment, notifier):
        self.calculator = calculator
        self.stock_checker = stock_checker
        self.payment = payment
        self.notifier = notifier

    def sell(self, medicine, count):
        if not self.stock_checker.has_enough(medicine, count):
            self.notifier.notify("Недостаточно товара")
            return False
        amount = self.calculator.calculate(medicine, count)
        ok = self.payment.pay(amount)
        if ok:
            medicine.quantity = medicine.quantity - count
            self.notifier.notify(f"Продажа «{medicine.name}» на {amount:.2f} руб.")
        return ok


def main():
    print("=== Аптека + SOLID ===\n")

    # S
    med = Medicine("Парацетамол", 80.0, 20)
    calc = SaleCalculator()
    checker = StockChecker()
    print(f"Стоимость 3 шт.: {calc.calculate(med, 3)}")
    print(f"Хватает 3 шт.? {checker.has_enough(med, 3)}")

    # O
    print("\n--- Оплата ---")
    cash = CashPayment()
    card = CardPayment()
    cash.pay(240)
    card.pay(240)

    # L
    print("\n--- Товары (подстановка) ---")
    products = [
        Tablet("Нурофен", 150, "200 мг"),
        Syrup("Амбробене", 220, 100),
    ]
    for p in products:
        print(p.get_info())

    # I
    print("\n--- Продажа и срок годности ---")
    item = PharmacyItem("Аспирин", 10, date(2027, 1, 1))
    item.sell(2)
    print(f"Просрочен? {item.is_expired()}")

    # D
    print("\n--- Продажа через сервис ---")
    service = SaleService(calc, checker, card, ConsoleNotifier())
    service.sell(med, 3)
    print(f"Остаток парацетамола: {med.quantity}")


if __name__ == "__main__":
    main()
