from sqlmodel import select
from app.models.orders_items_model import OrderItem
from app.models.orders_model import Order
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class OrderItemController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, OrderItem, "получение блюд в заказах")
    @staticmethod
    async def get_by_id(item_id, session):
        return await get_one(session, OrderItem, item_id, "получение позиции заказа", "Позиция заказа")
    @staticmethod
    async def create(data, session):
        return await create_one(session, OrderItem, data, "добавление блюда в заказ")
    @staticmethod
    async def update(item_id, data, session):
        return await update_one(session, OrderItem, item_id, data, "изменение позиции заказа", "Позиция заказа")
    @staticmethod
    async def delete(item_id, session):
        return await delete_one(session, OrderItem, item_id, "удаление позиции заказа", "Позиция заказа")
    @staticmethod
    async def by_order(order_id, session):
        try:
            if await session.get(Order, order_id) is None:
                raise NotFoundError("Заказ с указанным ID не найден")
            result = await session.exec(select(OrderItem).where(OrderItem.order_id == order_id))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение блюд заказа")
