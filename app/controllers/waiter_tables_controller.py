from sqlmodel import select
from app.models.waiters_tables_model import WaiterTable
from app.models.employees_model import Employee
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

class WaiterTableController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, WaiterTable, "получение назначений официантов")
    @staticmethod
    async def get_by_id(assignment_id, session):
        return await get_one(session, WaiterTable, assignment_id, "получение назначения", "Назначение")
    @staticmethod
    async def create(data, session):
        return await create_one(session, WaiterTable, data, "назначение официанта на стол")
    @staticmethod
    async def update(assignment_id, data, session):
        return await update_one(session, WaiterTable, assignment_id, data, "изменение назначения", "Назначение")
    @staticmethod
    async def delete(assignment_id, session):
        return await delete_one(session, WaiterTable, assignment_id, "удаление назначения", "Назначение")
    @staticmethod
    async def get_waiter_tables(waiter_id, session):
        try:
            if await session.get(Employee, waiter_id) is None:
                raise NotFoundError("Официант с указанным ID не найден")
            result = await session.exec(select(WaiterTable).where(
                WaiterTable.waiter_id == waiter_id,
                WaiterTable.unassigned_at.is_(None)
            ))
            return result.all()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение столов официанта")
