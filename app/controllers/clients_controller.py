from sqlmodel import select
from app.models.clients_model import Client
from app.models.orders_model import Order
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class ClientController:
    @staticmethod
    async def get_clients(session):
        return await get_all(session, Client, "получение клиентов")
    @staticmethod
    async def get_client_by_id(client_id, session):
        return await get_one(session, Client, client_id, "получение клиента", "Клиент")
    @staticmethod
    async def get_client_orders(client_id, session):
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
    async def create_client(data, session):
        return await create_one(session, Client, data, "создание клиента")
    @staticmethod
    async def update_client(client_id, data, session):
        return await update_one(session, Client, client_id, data, "изменение клиента", "Клиент")
    @staticmethod
    async def delete_client(client_id, session):
        return await delete_one(session, Client, client_id, "удаление клиента", "Клиент")
    @staticmethod
    async def get_by_phone(session, phone: str):
        try:
            result = await session.exec(
                select(Client).where(Client.phone == phone)
            )
            client = result.first()

            if not client:
                raise NotFoundError("Клиент с таким номером телефона не найден")

            return client
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение клиента по номеру телефона")
    @staticmethod
    async def get_by_email(session, email: str):
        try:
            result = await session.exec(
                select(Client).where(Client.email == email)
            )
            client = result.first()

            if not client:
                raise NotFoundError("Клиент с такой электронной почтой не найден")

            return client
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение клиента по электронной почте")