# Лабораторная работа №5
# Вариант 16. Серверы
# Функции высшего порядка, map, filter, reduce, генераторы


from functools import reduce


# Данные: список серверов (словари)
servers = [
    {"name": "web-01", "ip": "192.168.1.10", "ram": 16, "cpu_load": 45, "status": "active"},
    {"name": "db-01", "ip": "192.168.1.20", "ram": 64, "cpu_load": 78, "status": "active"},
    {"name": "cache-01", "ip": "192.168.1.30", "ram": 32, "cpu_load": 12, "status": "active"},
    {"name": "web-02", "ip": "192.168.1.11", "ram": 16, "cpu_load": 91, "status": "error"},
    {"name": "app-01", "ip": "192.168.1.40", "ram": 48, "cpu_load": 55, "status": "active"},
    {"name": "backup-01", "ip": "192.168.1.50", "ram": 8, "cpu_load": 5, "status": "stopped"},
]


def show_server(s):
    """Просто печатает один сервер"""
    print(f"  {s['name']} ({s['ip']}) RAM={s['ram']} CPU={s['cpu_load']}% [{s['status']}]")


# ---------- filter ----------
print("=== 1. Фильтрация по загрузке (CPU >= 50) через filter ===")
high_load = list(filter(lambda s: s["cpu_load"] >= 50, servers))
for s in high_load:
    show_server(s)


# ---------- map ----------
print("\n=== 2. Получение IP-адресов через map ===")
ips = list(map(lambda s: s["ip"], servers))
print(ips)


# ---------- sorted ----------
print("\n=== 3. Сортировка по RAM (sorted с key) ===")
by_ram = sorted(servers, key=lambda s: s["ram"])
for s in by_ram:
    show_server(s)


# ---------- поиск максимума ----------
print("\n=== 4. Самый загруженный сервер ===")
most_loaded = max(servers, key=lambda s: s["cpu_load"])
print(f"Самый загруженный: {most_loaded['name']} — {most_loaded['cpu_load']}%")


# ---------- any / all ----------
print("\n=== 5. Проверка наличия неисправных (any) ===")
has_error = any(s["status"] == "error" for s in servers)
print(f"Есть серверы со статусом error: {has_error}")

all_active = all(s["status"] == "active" for s in servers)
print(f"Все серверы active: {all_active}")


# ---------- reduce ----------
print("\n=== 6. Суммарная загрузка CPU через reduce ===")
total_cpu = reduce(lambda acc, s: acc + s["cpu_load"], servers, 0)
print(f"Сумма CPU: {total_cpu}")
print(f"Средняя загрузка: {total_cpu / len(servers):.1f}%")


# ---------- list comprehension ----------
print("\n=== 7. List comprehension: только имена активных ===")
active_names = [s["name"] for s in servers if s["status"] == "active"]
print(active_names)


# ---------- генератор ----------
def active_servers_generator(server_list):
    """Генератор активных серверов (yield)"""
    for s in server_list:
        if s["status"] == "active":
            yield s


print("\n=== 8. Генератор активных серверов ===")
for s in active_servers_generator(servers):
    show_server(s)


# ---------- свой итератор (простой класс) ----------
class ServerIterator:
    """Простой итератор по списку серверов"""

    def __init__(self, server_list):
        self.servers = server_list
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(self.servers):
            raise StopIteration
        s = self.servers[self.index]
        self.index = self.index + 1
        return s


print("\n=== 9. Свой итератор ===")
it = ServerIterator(servers)
# Берём первые 3 через next
print(next(it)["name"])
print(next(it)["name"])
print(next(it)["name"])


print("\n=== Готово ===")
