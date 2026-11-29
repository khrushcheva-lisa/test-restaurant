from sqlmodel import select
from app.models.inrgedients_model import Ingredient
from app.models.dishes_model import Dish
from app.models.dishes_ingredients_model import DishIngredient
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class IngredientController:
    @staticmethod
    async def get_ingredients(session):
        return await get_all(session, Ingredient, "получение ингредиентов")
    @staticmethod
    async def get_ingredient_by_id(ingredient_id, session):
        return await get_one(session, Ingredient, ingredient_id, "получение ингредиента", "Ингредиент")
    @staticmethod
    async def get_dishes_by_ingredient(ingredient_id, session):
        try:
            if await session.get(Ingredient, ingredient_id) is None:
                raise NotFoundError("Ингредиент с указанным ID не найден")
            result = await session.exec(
                select(Dish).join(DishIngredient, Dish.dish_id == DishIngredient.dish_id)
                .where(DishIngredient.ingredient_id == ingredient_id)
            )
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение блюд по ингредиенту")
    @staticmethod
    async def create_ingredient(data, session):
        return await create_one(session, Ingredient, data, "создание ингредиента")
    @staticmethod
    async def update_ingredient(ingredient_id, data, session):
        return await update_one(session, Ingredient, ingredient_id, data, "изменение ингредиента", "Ингредиент")
    @staticmethod
    async def delete_ingredient(ingredient_id, session):
        return await delete_one(session, Ingredient, ingredient_id, "удаление ингредиента", "Ингредиент")
