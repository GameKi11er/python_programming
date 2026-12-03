# Лабораторная работа №13
# Вариант 16. Аптека — лекарства
# MongoDB (документы) + Redis (кэш) — имитация на словарях
# В реальном проекте: pymongo + redis


# ========== «MongoDB»: коллекция документов ==========
# Каждый препарат — документ (словарь)

medicines_collection = []  # имитация коллекции MongoDB


def mongo_insert(doc):
    """INSERT документа"""
    medicines_collection.append(doc)
    print(f"[Mongo] Добавлен: {doc['name']}")


def mongo_find(filter_dict=None):
    """FIND с простой фильтрацией"""
    if filter_dict is None:
        return list(medicines_collection)
    result = []
    for doc in medicines_collection:
        ok = True
        for key, value in filter_dict.items():
            if doc.get(key) != value:
                ok = False
                break
        if ok:
            result.append(doc)
    return result


def mongo_find_one(filter_dict):
    found = mongo_find(filter_dict)
    return found[0] if found else None


def mongo_update(filter_dict, new_values):
    """UPDATE полей документа"""
    doc = mongo_find_one(filter_dict)
    if doc is None:
        return False
    for k, v in new_values.items():
        doc[k] = v
    print(f"[Mongo] Обновлён: {doc['name']}")
    return True


def mongo_delete(filter_dict):
    global medicines_collection
    before = len(medicines_collection)
    medicines_collection = [d for d in medicines_collection if not all(d.get(k) == v for k, v in filter_dict.items())]
    print(f"[Mongo] Удалено документов: {before - len(medicines_collection)}")


# ========== «Redis»: key-value кэш ==========
redis_store = {}


def redis_set(key, value):
    redis_store[key] = value
    print(f"[Redis] SET {key}")


def redis_get(key):
    return redis_store.get(key)


def redis_delete(key):
    if key in redis_store:
        del redis_store[key]
        print(f"[Redis] DEL {key}")


# ========== Бизнес-логика ==========

def add_medicine(name, manufacturer, substance, form, dosage, price, quantity, contraindications):
    doc = {
        "name": name,
        "manufacturer": manufacturer,
        "substance": substance,
        "form": form,
        "dosage": dosage,
        "price": price,
        "quantity": quantity,
        "contraindications": contraindications,  # список — как в MongoDB
    }
    mongo_insert(doc)
    # сбрасываем кэш поиска
    redis_delete("search:" + name.lower())
    # обновляем популярные
    update_popular()


def search_medicine(name):
    """Поиск с кэшем Redis"""
    cache_key = "search:" + name.lower()
    cached = redis_get(cache_key)
    if cached is not None:
        print(f"[Redis] CACHE HIT для «{name}»")
        return cached

    print(f"[Redis] CACHE MISS для «{name}» — идём в Mongo")
    found = mongo_find({"name": name})
    redis_set(cache_key, found)
    return found


def update_popular():
    """Популярные = топ по количеству (упрощённо)"""
    sorted_meds = sorted(medicines_collection, key=lambda d: d["quantity"], reverse=True)
    top = [d["name"] for d in sorted_meds[:3]]
    redis_set("popular", top)


def availability(name):
    """Наличие — в Redis для быстрого ответа"""
    key = "avail:" + name.lower()
    cached = redis_get(key)
    if cached is not None:
        print(f"[Redis] наличие из кэша: {cached}")
        return cached

    doc = mongo_find_one({"name": name})
    avail = doc is not None and doc["quantity"] > 0
    redis_set(key, avail)
    return avail


def main():
    print("=== Аптека: MongoDB + Redis (имитация) ===\n")

    add_medicine("Парацетамол", "Фармстандарт", "парацетамол", "таблетки", "500 мг", 85.0, 50,
                 ["аллергия", "печёночная недостаточность"])
    add_medicine("Ибупрофен", "Биосинтез", "ибупрофен", "таблетки", "200 мг", 120.0, 30,
                 ["язва", "астма"])
    add_medicine("Нурофен", "Reckitt", "ибупрофен", "суспензия", "100 мг/5мл", 280.0, 15,
                 ["возраст до 3 мес"])
    add_medicine("Аспирин", "Байер", "ацетилсалициловая кислота", "таблетки", "500 мг", 95.0, 40,
                 ["язва", "гемофилия"])

    print("\n--- Все документы ---")
    for d in mongo_find():
        print(f"  {d['name']}: {d['price']} руб., ост. {d['quantity']}, "
              f"противоп.: {d['contraindications']}")

    print("\n--- Поиск (первый раз — miss, второй — hit) ---")
    print(search_medicine("Парацетамол"))
    print(search_medicine("Парацетамол"))

    print("\n--- Популярные (из Redis) ---")
    print(redis_get("popular"))

    print("\n--- Наличие ---")
    print("Ибупрофен в наличии?", availability("Ибупрофен"))

    print("\n--- Обновление цены ---")
    mongo_update({"name": "Аспирин"}, {"price": 99.0})
    redis_delete("search:аспирин")  # инвалидация кэша

    print("\nГотово")


if __name__ == "__main__":
    main()
