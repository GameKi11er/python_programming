# Лабораторная работа №14
# Вариант 16. Аптека — лекарства
# REST API на FastAPI + Pydantic
# Запуск:
#   uvicorn lab14_variant16_fastapi_pharmacy:app --reload --port 8000
# Документация:
#   http://127.0.0.1:8000/docs

from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Аптека API", version="1.0")

# ---------- Pydantic-схемы ----------

class MedicineCreate(BaseModel):
    name: str = Field(..., min_length=1)
    manufacturer: str
    substance: str
    form: str
    price: float = Field(..., gt=0)
    quantity: int = Field(..., ge=0)
    category: str


class MedicineUpdate(BaseModel):
    name: Optional[str] = None
    manufacturer: Optional[str] = None
    substance: Optional[str] = None
    form: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    quantity: Optional[int] = Field(None, ge=0)
    category: Optional[str] = None


class Medicine(MedicineCreate):
    id: int


# ---------- «База» в памяти ----------
medicines: List[Medicine] = []
next_id = 1


# ---------- endpoints ----------

@app.get("/")
def root():
    return {"message": "Аптека API. Смотри /docs"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/medicines", response_model=List[Medicine])
def list_medicines(category: Optional[str] = None):
    """Список лекарств, можно фильтровать ?category=таблетки"""
    if category:
        return [m for m in medicines if m.category.lower() == category.lower()]
    return medicines


@app.get("/medicines/{medicine_id}", response_model=Medicine)
def get_medicine(medicine_id: int):
    for m in medicines:
        if m.id == medicine_id:
            return m
    raise HTTPException(status_code=404, detail="Лекарство не найдено")


@app.post("/medicines", response_model=Medicine, status_code=201)
def create_medicine(data: MedicineCreate):
    global next_id
    med = Medicine(id=next_id, **data.model_dump())
    next_id += 1
    medicines.append(med)
    return med


@app.put("/medicines/{medicine_id}", response_model=Medicine)
def update_medicine(medicine_id: int, data: MedicineUpdate):
    for i, m in enumerate(medicines):
        if m.id == medicine_id:
            updates = data.model_dump(exclude_unset=True)
            updated = m.model_copy(update=updates)
            medicines[i] = updated
            return updated
    raise HTTPException(status_code=404, detail="Лекарство не найдено")


@app.delete("/medicines/{medicine_id}")
def delete_medicine(medicine_id: int):
    for i, m in enumerate(medicines):
        if m.id == medicine_id:
            deleted = medicines.pop(i)
            return {"deleted": deleted}
    raise HTTPException(status_code=404, detail="Лекарство не найдено")


# стартовые данные
@app.on_event("startup")
def seed():
    global next_id
    if medicines:
        return
    samples = [
        MedicineCreate(name="Парацетамол", manufacturer="Фармстандарт",
                       substance="парацетамол", form="таблетки",
                       price=85.0, quantity=50, category="обезболивающие"),
        MedicineCreate(name="Ибупрофен", manufacturer="Биосинтез",
                       substance="ибупрофен", form="таблетки",
                       price=120.0, quantity=30, category="обезболивающие"),
        MedicineCreate(name="Амбробене", manufacturer="Teva",
                       substance="амброксол", form="сироп",
                       price=220.0, quantity=15, category="от кашля"),
    ]
    for s in samples:
        medicines.append(Medicine(id=next_id, **s.model_dump()))
        next_id += 1


if __name__ == "__main__":
    import uvicorn
    print("Запуск: http://127.0.0.1:8000  |  docs: /docs")
    uvicorn.run(app, host="127.0.0.1", port=8000)
