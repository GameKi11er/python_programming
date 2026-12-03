# Лабораторная работа №11
# Вариант 16 — Склад
# SQLite: таблицы, ключи, JOIN, CRUD


import sqlite3
import os

DB_NAME = "warehouse_lab11.db"


def connect():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # чтобы обращаться по имени колонки
    return conn


def create_tables(conn):
    cur = conn.cursor()

    # Склады
    cur.execute("""
        CREATE TABLE IF NOT EXISTS warehouses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT
        )
    """)

    # Товары
    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL
        )
    """)

    # Операции склада (приход/расход)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stock_operations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            warehouse_id INTEGER NOT NULL,
            op_type TEXT NOT NULL,   -- 'in' или 'out'
            quantity INTEGER NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id),
            FOREIGN KEY (warehouse_id) REFERENCES warehouses(id)
        )
    """)
    conn.commit()
    print("Таблицы созданы")


def seed_data(conn):
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM warehouses")
    if cur.fetchone()[0] > 0:
        return  # уже есть данные

    cur.execute("INSERT INTO warehouses (name, address) VALUES (?, ?)",
                ("Основной", "ул. Складская, 1"))
    cur.execute("INSERT INTO warehouses (name, address) VALUES (?, ?)",
                ("Резервный", "ул. Запасная, 5"))

    cur.execute("INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
                ("Болт M8", "крепеж", 5.5))
    cur.execute("INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
                ("Гайка M8", "крепеж", 3.0))
    cur.execute("INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
                ("Краска", "материалы", 450.0))

    # приходы
    cur.execute("INSERT INTO stock_operations (product_id, warehouse_id, op_type, quantity) VALUES (1, 1, 'in', 100)")
    cur.execute("INSERT INTO stock_operations (product_id, warehouse_id, op_type, quantity) VALUES (2, 1, 'in', 200)")
    cur.execute("INSERT INTO stock_operations (product_id, warehouse_id, op_type, quantity) VALUES (3, 2, 'in', 50)")
    # расход
    cur.execute("INSERT INTO stock_operations (product_id, warehouse_id, op_type, quantity) VALUES (1, 1, 'out', 20)")

    conn.commit()
    print("Тестовые данные добавлены")


def show_products(conn):
    print("\n--- Товары ---")
    cur = conn.cursor()
    cur.execute("SELECT id, name, category, price FROM products")
    for row in cur.fetchall():
        print(f"  {row['id']}. {row['name']} [{row['category']}] — {row['price']} руб.")


def show_operations(conn):
    print("\n--- Операции (JOIN) ---")
    cur = conn.cursor()
    cur.execute("""
        SELECT so.id, p.name AS product, w.name AS warehouse,
               so.op_type, so.quantity
        FROM stock_operations so
        JOIN products p ON p.id = so.product_id
        JOIN warehouses w ON w.id = so.warehouse_id
        ORDER BY so.id
    """)
    for row in cur.fetchall():
        tip = "приход" if row["op_type"] == "in" else "расход"
        print(f"  #{row['id']}: {tip} {row['quantity']} × {row['product']} → {row['warehouse']}")


def stock_balance(conn):
    """Остаток = сумма приходов − сумма расходов"""
    print("\n--- Остатки по товарам ---")
    cur = conn.cursor()
    cur.execute("""
        SELECT p.name,
               COALESCE(SUM(CASE WHEN so.op_type = 'in' THEN so.quantity ELSE 0 END), 0) -
               COALESCE(SUM(CASE WHEN so.op_type = 'out' THEN so.quantity ELSE 0 END), 0) AS balance
        FROM products p
        LEFT JOIN stock_operations so ON so.product_id = p.id
        GROUP BY p.id, p.name
    """)
    for row in cur.fetchall():
        print(f"  {row['name']}: {row['balance']} шт.")


def add_operation(conn, product_id, warehouse_id, op_type, quantity):
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO stock_operations (product_id, warehouse_id, op_type, quantity) VALUES (?, ?, ?, ?)",
        (product_id, warehouse_id, op_type, quantity)
    )
    conn.commit()
    print("Операция добавлена")


def main():
    # удалить старую БД для чистого запуска (по желанию)
    # if os.path.exists(DB_NAME):
    #     os.remove(DB_NAME)

    conn = connect()
    create_tables(conn)
    seed_data(conn)

    show_products(conn)
    show_operations(conn)
    stock_balance(conn)

    print("\n--- Добавляем расход 10 болтов ---")
    add_operation(conn, 1, 1, "out", 10)
    stock_balance(conn)

    conn.close()
    print("\nГотово. Файл БД:", DB_NAME)


if __name__ == "__main__":
    main()
