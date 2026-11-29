from sqlmodel import select
from app.models.employees_model import Employee
from app.models.positions_model import Position
from app.controllers.exceptions import NotFoundError
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one
from app.controllers.utils import rollback_and_raise

class EmployeeController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, Employee, "получение сотрудников")
    @staticmethod
    async def get_by_id(employee_id, session):
        return await get_one(session, Employee, employee_id, "получение сотрудника", "Сотрудник")
    @staticmethod
    async def get_by_position(position_name, session):
        try:
            result = await session.exec(select(Employee).join(Position).where(Position.name == position_name))
            return result.all()
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение сотрудников по должности")
    @staticmethod
    async def create(data, session):
        return await create_one(session, Employee, data, "создание сотрудника")
    @staticmethod
    async def update(employee_id, data, session):
        return await update_one(session, Employee, employee_id, data, "изменение сотрудника", "Сотрудник")
    @staticmethod
    async def delete(employee_id, session):
        return await delete_one(session, Employee, employee_id, "удаление сотрудника", "Сотрудник")
    @staticmethod
    async def get_by_phone(session, phone: str):
        try:
            result = await session.exec(
                select(Employee).where(Employee.phone == phone)
            )
            employee = result.first()

            if not employee:
                raise NotFoundError("Сотрудник с таким номером телефона не найден")
            return employee
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение сотрудника по номеру телефона")


    @staticmethod
    async def get_by_email(session, email: str):
        try:
            result = await session.exec(
            select(Employee).where(Employee.email == email)
            )
            employee = result.first()

            if not employee:
                raise NotFoundError("Сотрудник с такой электронной почтой не найден")
            return employee        
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение сотрудника по электронной почте")

