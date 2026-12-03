# Лабораторная работа №1
# Вариант 16. Банковские операции


def get_operations():
    """Получаем список операций от пользователя"""
    operations = []
    count = int(input("Сколько операций хотите ввести? "))
    
    # Проверка, что количество не отрицательное
    if count < 0:
        print("Ошибка: количество не может быть отрицательным")
        return []
    
    print("Вводите суммы: + число = пополнение, - число = списание")
    for i in range(count):
        value = float(input(f"Операция {i + 1}: "))
        operations.append(value)
    
    return operations


def calculate_total_change(operations):
    """Считаем итоговое изменение баланса"""
    total = 0
    for op in operations:
        total = total + op
    return total


def calculate_deposits(operations):
    """Считаем общую сумму пополнений (только положительные)"""
    total = 0
    for op in operations:
        if op > 0:
            total = total + op
    return total


def calculate_withdrawals(operations):
    """Считаем общую сумму списаний (только отрицательные, берём по модулю)"""
    total = 0
    for op in operations:
        if op < 0:
            total = total + abs(op)
    return total


def find_max_deposit(operations):
    """Находим максимальное пополнение"""
    max_dep = 0
    found = False
    for op in operations:
        if op > 0:
            if not found or op > max_dep:
                max_dep = op
                found = True
    if found:
        return max_dep
    else:
        return 0


def find_max_withdrawal(operations):
    """Находим максимальное списание (самое большое по модулю)"""
    max_with = 0
    found = False
    for op in operations:
        if op < 0:
            amount = abs(op)
            if not found or amount > max_with:
                max_with = amount
                found = True
    if found:
        return max_with
    else:
        return 0


def count_operations(operations):
    """Считаем количество пополнений и списаний"""
    deposits_count = 0
    withdrawals_count = 0
    for op in operations:
        if op > 0:
            deposits_count = deposits_count + 1
        elif op < 0:
            withdrawals_count = withdrawals_count + 1
    return deposits_count, withdrawals_count


def main():
    print("=== Анализ банковских операций ===")
    print()
    
    operations = get_operations()
    
    if len(operations) == 0:
        print("Нет операций для анализа")
        return
    
    # Вычисляем всё
    total_change = calculate_total_change(operations)
    total_deposits = calculate_deposits(operations)
    total_withdrawals = calculate_withdrawals(operations)
    max_deposit = find_max_deposit(operations)
    max_withdrawal = find_max_withdrawal(operations)
    dep_count, with_count = count_operations(operations)
    
    # Выводим результаты
    print()
    print("=== Результаты ===")
    print(f"Итоговое изменение баланса: {total_change:.2f}")
    print(f"Общая сумма пополнений: {total_deposits:.2f}")
    print(f"Общая сумма списаний: {total_withdrawals:.2f}")
    print(f"Максимальное пополнение: {max_deposit:.2f}")
    print(f"Максимальное списание: {max_withdrawal:.2f}")
    print(f"Количество пополнений: {dep_count}")
    print(f"Количество списаний: {with_count}")


if __name__ == "__main__":
    main()
