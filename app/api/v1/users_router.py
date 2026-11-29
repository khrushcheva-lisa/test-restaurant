from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.auth_router import admin_only
from app.api.v1.errors import controller_http_error
from app.schemas.users_schema import UserCreate, UserUpdate, UserResponse
from app.controllers.users_controller import UserController

router=APIRouter(prefix="/users",tags=["Users"])
@router.get("/{user_id}",response_model=UserResponse, summary="Получение информации о пользователе")
async def get_user(user_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(admin_only)):
    """
    Получение информации о пользователе
    param user_id: ID пользователя
    param session: SQLAlchemy сессия
    return: Объект пользователя
    """
    try:
        return await UserController.get_by_id(user_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{user_id}",response_model=UserResponse, summary="Обновление информации о пользователе")
async def update_user(user_id:PositiveID,data:UserUpdate,session:AsyncSession=Depends(get_db),_=Depends(admin_only)):
    """
    Обновление информации о пользователе
    param user_id: ID пользователя
    param data: Данные для обновления пользователя
    param session: SQLAlchemy сессия
    return: Объект обновленного пользователя
    """
    try:
        return await UserController.update(user_id,data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{user_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление пользователя")
async def delete_user(user_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(admin_only)):
    """
    Удаление пользователя
    param user_id: ID пользователя
    param session: SQLAlchemy сессия
    return: None
    """
    try:
        await UserController.delete(user_id,session)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
