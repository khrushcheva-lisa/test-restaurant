from datetime import date
from sqlmodel import select
from app.models.menus_model import Menu
from app.models.menus_dishes_model import MenuDish
from app.models.dishes_model import Dish
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError, ConflictError
from app.controllers.utils import rollback_and_raise

class MenuController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, Menu, "получение меню")
    @staticmethod
    async def get_by_id(menu_id, session):
        return await get_one(session, Menu, menu_id, "получение меню", "Меню")
    @staticmethod
    async def get_active(session):
        try:
            result = await session.exec(select(Menu).where(
                Menu.is_active == True,
                Menu.valid_from <= date.today(),
                Menu.valid_to >= date.today()
            ))
            return result.all()
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение действующего меню")
    @staticmethod
    async def create(data, session):
        if data.valid_to < data.valid_from:
            raise ConflictError("Дата окончания меню не может быть раньше даты начала")
        return await create_one(session, Menu, data, "создание меню")
    @staticmethod
    async def update(menu_id, data, session):
        values = data.model_dump(exclude_unset=True, exclude_none=True)
        current = await get_one(session, Menu, menu_id, "изменение меню", "Меню")
        valid_from = values.get("valid_from", current.valid_from)
        valid_to = values.get("valid_to", current.valid_to)
        if valid_to < valid_from:
            raise ConflictError("Дата окончания меню не может быть раньше даты начала")
        return await update_one(session, Menu, menu_id, data, "изменение меню", "Меню")
    @staticmethod
    async def delete(menu_id, session):
        return await delete_one(session, Menu, menu_id, "удаление меню", "Меню")
    @staticmethod
    async def get_dishes(menu_id, session):
        try:
            if await session.get(Menu, menu_id) is None:
                raise NotFoundError("Меню с указанным ID не найдено")
            result = await session.exec(select(Dish).join(
                MenuDish, MenuDish.dish_id == Dish.dish_id
            ).where(MenuDish.menu_id == menu_id))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение блюд меню")
