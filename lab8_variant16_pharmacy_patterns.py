# Лабораторная работа №8
# Вариант 16. Аптека
# Паттерны: Factory, Strategy, Observer


from abc import ABC, abstractmethod


# ========== FACTORY ==========
# Создаём разные типы товаров через фабрику

class Product(ABC):
    def __init__(self, name, price):
        self.name = name
        self.price = price

    @abstractmethod
    def get_type(self):
        pass


class Medicine(Product):
    def get_type(self):
        return "лекарство"


class MedicalDevice(Product):
    def get_type(self):
        return "медицинское изделие"


class Cosmetic(Product):
    def get_type(self):
        return "косметическое средство"


class ProductFactory:
    """Фабрика товаров"""
    @staticmethod
    def create(product_type, name, price):
        if product_type == "medicine":
            return Medicine(name, price)
        elif product_type == "device":
            return MedicalDevice(name, price)
        elif product_type == "cosmetic":
            return Cosmetic(name, price)
        else:
            print("Неизвестный тип товара")
            return None


# ========== STRATEGY ==========
# Разные способы расчёта цены

class PriceStrategy(ABC):
    @abstractmethod
    def calculate(self, base_price):
        pass


class StandardPrice(PriceStrategy):
    def calculate(self, base_price):
        return base_price


class DiscountPrice(PriceStrategy):
    def __init__(self, percent):
        self.percent = percent

    def calculate(self, base_price):
        return base_price * (1 - self.percent / 100)


class LoyaltyPrice(PriceStrategy):
    def calculate(self, base_price):
        # постоянная скидка 5% + округление
        return round(base_price * 0.95, 2)


class PriceCalculator:
    def __init__(self, strategy):
        self.strategy = strategy

    def set_strategy(self, strategy):
        self.strategy = strategy

    def get_price(self, base_price):
        return self.strategy.calculate(base_price)


# ========== OBSERVER ==========
# При изменении остатка уведомляем подписчиков

class Observer(ABC):
    @abstractmethod
    def update(self, message):
        pass


class ConsoleObserver(Observer):
    def update(self, message):
        print(f"[Консоль] {message}")


class LogObserver(Observer):
    def __init__(self):
        self.logs = []

    def update(self, message):
        self.logs.append(message)
        print(f"[Лог] записано: {message}")


class Stock:
    """Субъект: хранит остаток и уведомляет наблюдателей"""
    def __init__(self, product_name, quantity):
        self.product_name = product_name
        self.quantity = quantity
        self.observers = []

    def attach(self, observer):
        self.observers.append(observer)

    def notify(self, message):
        for obs in self.observers:
            obs.update(message)

    def sell(self, count):
        if count > self.quantity:
            self.notify(f"Не хватает «{self.product_name}» (есть {self.quantity})")
            return
        self.quantity = self.quantity - count
        self.notify(f"Продано {count} «{self.product_name}». Остаток: {self.quantity}")
        if self.quantity < 5:
            self.notify(f"Внимание! Низкий остаток «{self.product_name}»: {self.quantity}")


def main():
    print("=== Аптека + паттерны ===\n")

    # Factory
    print("--- Factory ---")
    p1 = ProductFactory.create("medicine", "Парацетамол", 80)
    p2 = ProductFactory.create("device", "Тонометр", 2500)
    p3 = ProductFactory.create("cosmetic", "Крем", 450)
    for p in [p1, p2, p3]:
        print(f"{p.get_type()}: {p.name} — {p.price} руб.")

    # Strategy
    print("\n--- Strategy (цена) ---")
    calc = PriceCalculator(StandardPrice())
    print(f"Стандарт: {calc.get_price(1000)}")

    calc.set_strategy(DiscountPrice(10))
    print(f"Скидка 10%: {calc.get_price(1000)}")

    calc.set_strategy(LoyaltyPrice())
    print(f"Лояльность: {calc.get_price(1000)}")

    # Observer
    print("\n--- Observer (остатки) ---")
    stock = Stock("Ибупрофен", 12)
    stock.attach(ConsoleObserver())
    log = LogObserver()
    stock.attach(log)

    stock.sell(3)
    stock.sell(5)
    stock.sell(10)  # не хватит

    print(f"\nЗаписей в логе: {len(log.logs)}")


if __name__ == "__main__":
    main()
