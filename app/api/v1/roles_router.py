from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.errors import controller_http_error
from app.api.v1.auth_router import manager_or_admin
from app.schemas.roles_schema import RoleCreate, RoleUpdate, RoleResponse
from app.controllers.roles_controller import RoleController

router = APIRouter(prefix="/roles", tags=["Roles"])

@router.get("/", response_model=list[RoleResponse], summary="Получение списка всех ролей")
async def get_roles(session: AsyncSession = Depends(get_db)):
    """
    Получение списка всех ролей
    param session: SQLAlchemy сессия
    return: Список объектов ролей
    """
    try: 
        return await RoleController.get_all(session)
    except Exception as exc: 
        raise controller_http_error(exc)


@router.get("/{role_id}", response_model=RoleResponse, summary="Получение информации о роли")
async def get_role_by_id(role_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о роли
    param role_id: ID роли
    param session: SQLAlchemy сессия
    return: Объект роли
    """
    try: 
        return await RoleController.get_by_id(role_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED, summary="Создание новой роли")
async def create_role(data: RoleCreate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание новой роли
    param data: Данные для создания роли
    param session: SQLAlchemy сессия
    return: Объект созданной роли
    """
    try: 
        return await RoleController.create(data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{role_id}", response_model=RoleResponse, summary="Обновление информации о роли")
async def update_role(role_id: PositiveID, data: RoleUpdate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о роли
    param role_id: ID роли
    param data: Данные для обновления роли
    param session: SQLAlchemy сессия
    return: Объект обновленной роли
    """
    try: 
        return await RoleController.update(role_id, data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление роли")
async def delete_role(role_id: PositiveID, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление роли
    param role_id: ID роли
    param session: SQLAlchemy сессия
    return: None
    """
    try: 
        await RoleController.delete(role_id, session)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
