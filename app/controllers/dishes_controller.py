from sqlmodel import select
from app.models.dishes_model import Dish
from app.models.dishes_categories_model import Category
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class DishController:
    @staticmethod
    async def get_dishes(session):
        return await get_all(session, Dish, "получение списка блюд")
    @staticmethod
    async def get_dishes_by_category(category_id, session):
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
    async def get_dish_by_id(dish_id, session):
        return await get_one(session, Dish, dish_id, "получение блюда", "Блюдо")
    @staticmethod
    async def create_dish(data, session):
        return await create_one(session, Dish, data, "создание блюда")
    @staticmethod
    async def update_dish(dish_id, data, session):
        return await update_one(session, Dish, dish_id, data, "изменение блюда", "Блюдо")
    @staticmethod
    async def delete_dish(dish_id, session):
        return await delete_one(session, Dish, dish_id, "удаление блюда", "Блюдо")
