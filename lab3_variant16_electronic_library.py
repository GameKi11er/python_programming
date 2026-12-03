# Лабораторная работа №3
# Вариант 16. Электронная библиотека


class Document:
    """Базовый класс документа"""
    
    def __init__(self, title, author):
        self.title = title
        self.author = author
        self._size = 0  # защищённый атрибут (инкапсуляция)
    
    @property
    def size(self):
        return self._size
    
    @size.setter
    def size(self, value):
        if value < 0:
            print("Ошибка: размер не может быть отрицательным")
            return
        self._size = value
    
    def get_info(self):
        """Общий метод (будет переопределён)"""
        return f"Документ: {self.title}, автор: {self.author}"
    
    def get_volume(self):
        """Общий метод для объёма"""
        return 0


class TextDocument(Document):
    """Текстовый документ"""
    
    def __init__(self, title, author, pages):
        super().__init__(title, author)
        self.pages = pages
        self.size = pages * 2  # примерно 2 КБ на страницу
    
    def get_info(self):
        return f"Текст: «{self.title}» — {self.author}, {self.pages} стр."
    
    def get_volume(self):
        return self.pages


class Presentation(Document):
    """Презентация"""
    
    def __init__(self, title, author, slides):
        super().__init__(title, author)
        self.slides = slides
        self.size = slides * 50  # примерно 50 КБ на слайд
    
    def get_info(self):
        return f"Презентация: «{self.title}» — {self.author}, {self.slides} слайдов"
    
    def get_volume(self):
        return self.slides


class DocumentRepository:
    """Композиция: хранилище содержит документы"""
    
    def __init__(self, name):
        self.name = name
        self.documents = []
    
    def add(self, document):
        self.documents.append(document)
        print(f"Добавлен: {document.get_info()}")
    
    def show_all(self):
        print(f"\n=== Хранилище «{self.name}» ===")
        if len(self.documents) == 0:
            print("Пусто")
            return
        for i, doc in enumerate(self.documents):
            print(f"{i + 1}. {doc.get_info()} (размер ~{doc.size} КБ)")
    
    def total_volume(self):
        total = 0
        for doc in self.documents:
            total = total + doc.get_volume()
        return total


def main():
    print("=== Электронная библиотека ===")
    
    # Создаём хранилище (композиция)
    repo = DocumentRepository("Моя библиотека")
    
    # Создаём объекты разных типов (полиморфизм)
    doc1 = TextDocument("Python для начинающих", "Иванов", 120)
    doc2 = Presentation("Введение в ООП", "Петрова", 25)
    doc3 = TextDocument("Алгоритмы", "Сидоров", 300)
    doc4 = Presentation("Базы данных", "Козлов", 40)
    
    # Добавляем
    repo.add(doc1)
    repo.add(doc2)
    repo.add(doc3)
    repo.add(doc4)
    
    # Показываем всё
    repo.show_all()
    
    # Полиморфизм: вызываем один и тот же метод у разных объектов
    print("\n=== Полиморфный вызов get_info() ===")
    for doc in repo.documents:
        print(doc.get_info())
    
    # Ещё один полиморфный метод
    print("\n=== Объём документов ===")
    for doc in repo.documents:
        print(f"{doc.title}: объём = {doc.get_volume()}")
    
    print(f"\nСуммарный объём: {repo.total_volume()}")
    
    # Проверка инкапсуляции (setter)
    print("\n=== Проверка property ===")
    print(f"Размер первого документа: {doc1.size}")
    doc1.size = 250
    print(f"После изменения: {doc1.size}")
    doc1.size = -10  # ошибка
    print(f"После попытки отрицательного: {doc1.size}")


if __name__ == "__main__":
    main()
