# Лабораторная работа №2
# Вариант 16. Транспортные средства


def add_vehicles():
    """Добавляем транспортные средства"""
    vehicles = []
    count = int(input("Сколько транспортных средств добавить? "))
    
    if count < 0:
        print("Ошибка: количество не может быть отрицательным")
        return []
    
    for i in range(count):
        print(f"\nТранспортное средство {i + 1}:")
        vehicle_type = input("  Тип (автобус, легковой, грузовик и т.д.): ")
        model = input("  Модель: ")
        year = int(input("  Год выпуска: "))
        capacity = int(input("  Вместимость (мест/кг): "))
        fuel = float(input("  Расход топлива (л/100км): "))
        
        # Простая проверка
        if year < 1900 or year > 2026:
            print("  Предупреждение: странный год, но продолжаем")
        if capacity < 0 or fuel < 0:
            print("  Ошибка: вместимость и расход не могут быть отрицательными")
            continue
        
        vehicle = {
            "type": vehicle_type,
            "model": model,
            "year": year,
            "capacity": capacity,
            "fuel": fuel
        }
        vehicles.append(vehicle)
    
    return vehicles


def show_all(vehicles):
    """Показать все транспортные средства"""
    print("\n=== Все транспортные средства ===")
    if len(vehicles) == 0:
        print("Список пуст")
        return
    
    for i, v in enumerate(vehicles):
        print(f"{i + 1}. {v['type']} {v['model']} ({v['year']}), "
              f"вместимость: {v['capacity']}, расход: {v['fuel']} л/100км")


def find_by_type(vehicles, search_type):
    """Поиск по типу"""
    result = []
    for v in vehicles:
        if v["type"].lower() == search_type.lower():
            result.append(v)
    return result


def filter_by_capacity(vehicles, min_capacity):
    """Фильтрация по вместимости (больше или равно)"""
    result = []
    for v in vehicles:
        if v["capacity"] >= min_capacity:
            result.append(v)
    return result


def average_fuel(vehicles):
    """Средний расход топлива"""
    if len(vehicles) == 0:
        return 0
    total = 0
    for v in vehicles:
        total = total + v["fuel"]
    return total / len(vehicles)


def find_most_economical(vehicles):
    """Самый экономичный (минимальный расход)"""
    if len(vehicles) == 0:
        return None
    best = vehicles[0]
    for v in vehicles:
        if v["fuel"] < best["fuel"]:
            best = v
    return best


def unique_types(vehicles):
    """Список уникальных типов"""
    types_set = set()
    for v in vehicles:
        types_set.add(v["type"])
    return list(types_set)


def sort_by_fuel(vehicles):
    """Сортировка по расходу (по возрастанию)"""
    # Простая сортировка пузырьком для новичка
    sorted_list = vehicles.copy()
    n = len(sorted_list)
    for i in range(n):
        for j in range(0, n - i - 1):
            if sorted_list[j]["fuel"] > sorted_list[j + 1]["fuel"]:
                # Меняем местами
                temp = sorted_list[j]
                sorted_list[j] = sorted_list[j + 1]
                sorted_list[j + 1] = temp
    return sorted_list


def main():
    print("=== Работа с транспортными средствами ===")
    
    vehicles = []
    
    while True:
        print("\n===== МЕНЮ =====")
        print("1. Добавить транспорт")
        print("2. Показать все")
        print("3. Найти по типу")
        print("4. Фильтр по вместимости")
        print("5. Сортировка по расходу")
        print("6. Статистика")
        print("7. Уникальные типы")
        print("0. Выход")
        
        choice = input("Выберите действие: ")
        
        if choice == "1":
            new_vehicles = add_vehicles()
            vehicles.extend(new_vehicles)
            print(f"Добавлено: {len(new_vehicles)}")
        
        elif choice == "2":
            show_all(vehicles)
        
        elif choice == "3":
            search = input("Введите тип для поиска: ")
            found = find_by_type(vehicles, search)
            if len(found) == 0:
                print("Ничего не найдено")
            else:
                print(f"Найдено {len(found)}:")
                for v in found:
                    print(f"  {v['type']} {v['model']}, расход: {v['fuel']}")
        
        elif choice == "4":
            min_cap = int(input("Минимальная вместимость: "))
            filtered = filter_by_capacity(vehicles, min_cap)
            if len(filtered) == 0:
                print("Ничего не найдено")
            else:
                print(f"Найдено {len(filtered)}:")
                for v in filtered:
                    print(f"  {v['type']} {v['model']}, вместимость: {v['capacity']}")
        
        elif choice == "5":
            sorted_v = sort_by_fuel(vehicles)
            print("Отсортировано по расходу (от меньшего к большему):")
            for v in sorted_v:
                print(f"  {v['type']} {v['model']}: {v['fuel']} л/100км")
        
        elif choice == "6":
            avg = average_fuel(vehicles)
            best = find_most_economical(vehicles)
            print(f"Средний расход: {avg:.2f} л/100км")
            if best:
                print(f"Самый экономичный: {best['type']} {best['model']} "
                      f"({best['fuel']} л/100км)")
            else:
                print("Нет данных")
        
        elif choice == "7":
            types = unique_types(vehicles)
            print("Уникальные типы:")
            for t in types:
                print(f"  - {t}")
        
        elif choice == "0":
            print("Выход")
            break
        
        else:
            print("Неизвестный пункт меню")


if __name__ == "__main__":
    main()
