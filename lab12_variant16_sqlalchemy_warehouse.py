# Лабораторная работа №12
# Вариант 16 — Склад
# SQLAlchemy ORM: модели, связи, CRUD


from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()


class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String)

    operations = relationship("StockOperation", back_populates="warehouse")

    def __repr__(self):
        return f"<Warehouse {self.name}>"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String)
    price = Column(Float, nullable=False)

    operations = relationship("StockOperation", back_populates="product")

    def __repr__(self):
        return f"<Product {self.name}>"


class StockOperation(Base):
    __tablename__ = "stock_operations"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    op_type = Column(String, nullable=False)  # in / out
    quantity = Column(Integer, nullable=False)

    product = relationship("Product", back_populates="operations")
    warehouse = relationship("Warehouse", back_populates="operations")

    def __repr__(self):
        return f"<Op {self.op_type} {self.quantity}>"


def get_session():
    engine = create_engine("sqlite:///warehouse_lab12.db", echo=False)
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    return Session()


def seed(session):
    if session.query(Warehouse).count() > 0:
        return

    w1 = Warehouse(name="Основной", address="ул. Складская, 1")
    w2 = Warehouse(name="Резервный", address="ул. Запасная, 5")
    session.add_all([w1, w2])

    p1 = Product(name="Болт M8", category="крепеж", price=5.5)
    p2 = Product(name="Гайка M8", category="крепеж", price=3.0)
    p3 = Product(name="Краска", category="материалы", price=450.0)
    session.add_all([p1, p2, p3])
    session.flush()  # чтобы появились id

    session.add(StockOperation(product_id=p1.id, warehouse_id=w1.id, op_type="in", quantity=100))
    session.add(StockOperation(product_id=p2.id, warehouse_id=w1.id, op_type="in", quantity=200))
    session.add(StockOperation(product_id=p3.id, warehouse_id=w2.id, op_type="in", quantity=50))
    session.add(StockOperation(product_id=p1.id, warehouse_id=w1.id, op_type="out", quantity=15))
    session.commit()
    print("Тестовые данные добавлены")


def show_all(session):
    print("\n--- Склады ---")
    for w in session.query(Warehouse).all():
        print(f"  {w.id}. {w.name} ({w.address})")

    print("\n--- Товары ---")
    for p in session.query(Product).all():
        print(f"  {p.id}. {p.name} [{p.category}] — {p.price} руб.")

    print("\n--- Операции ---")
    ops = session.query(StockOperation).all()
    for op in ops:
        tip = "приход" if op.op_type == "in" else "расход"
        print(f"  #{op.id}: {tip} {op.quantity} × {op.product.name} → {op.warehouse.name}")


def balance(session):
    print("\n--- Остатки ---")
    products = session.query(Product).all()
    for p in products:
        income = sum(o.quantity for o in p.operations if o.op_type == "in")
        outcome = sum(o.quantity for o in p.operations if o.op_type == "out")
        print(f"  {p.name}: {income - outcome} шт.")


def add_out(session, product_name, warehouse_name, qty):
    product = session.query(Product).filter_by(name=product_name).first()
    warehouse = session.query(Warehouse).filter_by(name=warehouse_name).first()
    if not product or not warehouse:
        print("Товар или склад не найден")
        return
    op = StockOperation(
        product_id=product.id,
        warehouse_id=warehouse.id,
        op_type="out",
        quantity=qty
    )
    session.add(op)
    session.commit()
    print(f"Списано {qty} × {product_name}")


def main():
    session = get_session()
    seed(session)
    show_all(session)
    balance(session)

    print("\n--- Списание 10 болтов ---")
    add_out(session, "Болт M8", "Основной", 10)
    balance(session)

    session.close()
    print("\nГотово")


if __name__ == "__main__":
    main()
