from app.models.dishes_ingredients_model import DishIngredient
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one

class DishIngredientController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, DishIngredient, "получение составов блюд")
    @staticmethod
    async def get_by_id(item_id, session):
        return await get_one(session, DishIngredient, item_id, "получение состава блюда", "Связь блюда с ингредиентом")
    @staticmethod
    async def create(data, session):
        return await create_one(session, DishIngredient, data, "добавление ингредиента в блюдо")
    @staticmethod
    async def update(item_id, data, session):
        return await update_one(session, DishIngredient, item_id, data, "изменение состава блюда", "Связь блюда с ингредиентом")
    @staticmethod
    async def delete(item_id, session):
        return await delete_one(session, DishIngredient, item_id, "удаление ингредиента из блюда", "Связь блюда с ингредиентом")
