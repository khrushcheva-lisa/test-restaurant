from app.models.roles_model import Role
from app.controllers.crud_utils import get_all, get_one, create_one, update_one, delete_one

class RoleController:
    @staticmethod
    async def get_all(session):
        return await get_all(session, Role, "получение ролей")
    @staticmethod
    async def get_by_id(role_id, session):
        return await get_one(session, Role, role_id, "получение роли", "Роль")
    @staticmethod
    async def create(data, session):
        return await create_one(session, Role, data, "создание роли")
    @staticmethod
    async def update(role_id, data, session):
        return await update_one(session, Role, role_id, data, "изменение роли", "Роль")
    @staticmethod
    async def delete(role_id, session):
        return await delete_one(session, Role, role_id, "удаление роли", "Роль")
