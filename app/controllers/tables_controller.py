from sqlmodel import select
from app.models.restaurant_tables_model import RestaurantTable
from app.models.statuses_tables_model import StatusTable
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.utils import rollback_and_raise

class TableController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, RestaurantTable, "получение столов")
    @staticmethod
    async def get_by_id(table_id, session):
        return await get_one(session, RestaurantTable, table_id, "получение стола", "Стол")
    @staticmethod
    async def get_free(session):
        try:
            result = await session.exec(select(StatusTable).where(
                StatusTable.name.in_(["Свободен", "Свободный", "free"])
            ))
            free_status = result.first()
            if free_status is None:
                return []
            result = await session.exec(select(RestaurantTable).where(
                RestaurantTable.status_id == free_status.status_id
            ))
            return result.all()
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение свободных столов")
    @staticmethod
    async def create(data, session):
        return await create_one(session, RestaurantTable, data, "создание стола")
    @staticmethod
    async def update(table_id, data, session):
        return await update_one(session, RestaurantTable, table_id, data, "изменение стола", "Стол")
    @staticmethod
    async def delete(table_id, session):
        return await delete_one(session, RestaurantTable, table_id, "удаление стола", "Стол")
