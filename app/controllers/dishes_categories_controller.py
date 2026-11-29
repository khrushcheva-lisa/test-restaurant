from sqlmodel import select
from app.models.dishes_model import Dish
from app.models.dishes_categories_model import Category
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class CategoryController:
    @staticmethod
    async def get_categories(session):
        return await get_all(session, Category, "получение категорий")
    @staticmethod
    async def get_category_by_id(category_id, session):
        return await get_one(session, Category, category_id, "получение категории", "Категория")
    @staticmethod
    async def get_category_dishes(category_id, session):
        try:
            if await session.get(Category, category_id) is None:
                raise NotFoundError("Категория с указанным ID не найдена")
            result = await session.exec(select(Dish).where(Dish.category_dishes_id == category_id))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение блюд категории")
    @staticmethod
    async def create_category(data, session):
        return await create_one(session, Category, data, "создание категории")
    @staticmethod
    async def update_category(category_id, data, session):
        return await update_one(session, Category, category_id, data, "изменение категории", "Категория")
    @staticmethod
    async def delete_category(category_id, session):
        return await delete_one(session, Category, category_id, "удаление категории", "Категория")
