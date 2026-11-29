import asyncio
from sqlmodel import select
from app.models.users_model import User
from app.models.users_roles_model import UserRole
from app.models.roles_model import Role
from app.models.employees_model import Employee
from app.core.security import hash_password
from app.controllers.crud_utils import get_all, get_one, delete_one
from app.controllers.exceptions import NotFoundError, ConflictError
from app.controllers.utils import rollback_and_raise

class UserController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, User, "получение пользователей")
    @staticmethod
    async def get_by_id(user_id, session):
        return await get_one(session, User, user_id, "получение пользователя", "Пользователь")
    @staticmethod
    async def create(data, session):
        try:
            result = await session.exec(select(User).where(User.login == data.login))
            if result.first() is not None:
                raise ConflictError("Пользователь с таким логином уже существует")
            if data.employee_id is not None and await session.get(Employee, data.employee_id) is None:
                raise NotFoundError("Сотрудник с указанным ID не найден")
            role = await session.get(Role, data.role_id)
            if role is None:
                raise NotFoundError("Роль с указанным ID не найдена")
            user = User(login=data.login, password_hash=await asyncio.to_thread(hash_password, data.password), employee_id=data.employee_id)
            session.add(user)
            await session.flush()
            session.add(UserRole(user_id=user.user_id, role_id=role.role_id))
            await session.commit()
            await session.refresh(user)
            return user
        except (NotFoundError, ConflictError):
            await session.rollback()
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "создание пользователя")
    @staticmethod
    async def update(user_id, data, session):
        try:
            user = await session.get(User, user_id)
            if user is None:
                raise NotFoundError("Пользователь с указанным ID не найден")
            values = data.model_dump(exclude_unset=True)
            if values.get("login"):
                result = await session.exec(select(User).where(User.login == values["login"], User.user_id != user_id))
                if result.first() is not None:
                    raise ConflictError("Пользователь с таким логином уже существует")
            if values.get("employee_id") is not None and await session.get(Employee, values["employee_id"]) is None:
                raise NotFoundError("Сотрудник с указанным ID не найден")
            if values.get("password"):
                user.password_hash = await asyncio.to_thread(hash_password, values.pop("password"))
            else:
                values.pop("password", None)
            for key, value in values.items():
                setattr(user, key, value)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user
        except (NotFoundError, ConflictError):
            await session.rollback()
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "изменение пользователя")
    @staticmethod
    async def delete(user_id, session):
        try:
            user = await session.get(User, user_id)
            if user is None:
                raise NotFoundError("Пользователь с указанным ID не найден")
            result = await session.exec(select(UserRole).where(UserRole.user_id == user_id))
            for link in result.all():
                await session.delete(link)
            await session.delete(user)
            await session.commit()
        except NotFoundError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "удаление пользователя")
