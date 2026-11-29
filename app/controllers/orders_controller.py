from sqlmodel import select
from app.models.orders_model import Order
from app.models.clients_model import Client
from app.models.employees_model import Employee
from app.models.restaurant_tables_model import RestaurantTable
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class OrderController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, Order, "получение заказов")
    @staticmethod
    async def get_by_id(order_id, session):
        return await get_one(session, Order, order_id, "получение заказа", "Заказ")
    @staticmethod
    async def create(data, session):
        return await create_one(session, Order, data, "создание заказа")
    @staticmethod
    async def update(order_id, data, session):
        return await update_one(session, Order, order_id, data, "изменение заказа", "Заказ")
    @staticmethod
    async def delete(order_id, session):
        return await delete_one(session, Order, order_id, "отмена заказа", "Заказ")
    @staticmethod
    async def by_client(client_id, session):
        try:
            if await session.get(Client, client_id) is None:
                raise NotFoundError("Клиент с указанным ID не найден")
            result = await session.exec(select(Order).where(Order.client_id == client_id))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение заказов клиента")
    @staticmethod
    async def by_waiter(waiter_id, session):
        try:
            if await session.get(Employee, waiter_id) is None:
                raise NotFoundError("Сотрудник с указанным ID не найден")
            result = await session.exec(select(Order).where(Order.waiter_id == waiter_id))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение заказов официанта")
    @staticmethod
    async def by_table(table_id, session):
        try:
            if await session.get(RestaurantTable, table_id) is None:
                raise NotFoundError("Стол с указанным ID не найден")
            result = await session.exec(select(Order).where(Order.table_id == table_id))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение заказов стола")
