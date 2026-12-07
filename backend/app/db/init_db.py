from sqlalchemy import text

from app.db.base import Base
from app.db.fts import FTS_DDL
from app.db.session import SessionLocal, engine
from app.models.category import Category

# Справочник категорий
DEFAULT_CATEGORIES = [
    ("auth", "Авторизация", "Проблемы входа"),
    ("billing", "Оплата", "Платежи и возвраты"),
    ("delivery", "Доставка", "Заказы и трекинг"),
    ("technical", "Технические проблемы", "Ошибки и сбои"),
    ("account", "Аккаунт", "Профиль и настройки"),
    ("other", "Прочее", "Всё остальное"),
]


def init_db():
    print("Создаем таблицы...")
    Base.metadata.create_all(bind=engine)

    print("Создаем FTS5 и триггеры...")
    with engine.begin() as conn:
        for stmt in FTS_DDL:
            conn.execute(text(stmt))

    print("Заполняем категории...")
    with SessionLocal() as db:
        for code, name, desc in DEFAULT_CATEGORIES:
            if not db.get(Category, code):
                db.add(Category(code=code, name_ru=name, description=desc))
        db.commit()
    print("База данных готова.")


if __name__ == "__main__":
    init_db()