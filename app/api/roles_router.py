from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.errors import controller_http_error
from app.api.auth_router import manager_or_admin
from app.schemas.roles_schema import RoleCreate, RoleUpdate, RoleResponse
from app.controllers.roles_controller import RoleController

router = APIRouter(prefix="/roles", tags=["Roles"])

@router.get("/", response_model=list[RoleResponse], summary="Получение списка всех ролей")
async def get_roles(db: AsyncSession = Depends(get_db)):
    """
    Получение списка всех ролей
    """
    try: 
        return await RoleController.get_all(db)
    except Exception as exc: 
        raise controller_http_error(exc)


@router.get("/{role_id}", response_model=RoleResponse, summary="Получение информации о роли")
async def get_role_by_id(role_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение информации о роли
    """
    try: 
        return await RoleController.get_by_id(role_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED, summary="Создание новой роли")
async def create_role(data: RoleCreate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание новой роли
    """
    try: 
        return await RoleController.create(data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{role_id}", response_model=RoleResponse, summary="Обновление информации о роли")
async def update_role(role_id: PositiveID, data: RoleUpdate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о роли
    """
    try: 
        return await RoleController.update(role_id, data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление роли")
async def delete_role(role_id: PositiveID, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление роли
    """
    try: 
        await RoleController.delete(role_id, db)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
