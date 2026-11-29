from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.models.users_model import User
from app.controllers.auth_controller import AuthController
from app.schemas.auth_schema import TokenResponse, RefreshRequest, UserCreate, UserRead
from app.api.errors import controller_http_error
from app.controllers.exceptions import ForbiddenError

router=APIRouter(prefix="/auth",tags=["Authentication"])
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/auth/login")

@router.post("/login",response_model=TokenResponse,summary="Вход и получение пары JWT")
async def login(form:OAuth2PasswordRequestForm=Depends(),db:AsyncSession=Depends(get_db)):
    """
    Вход и получение пары JWT
    :param form: Данные формы с именем пользователя и паролем
    :param db: SQLAlchemy сессия
    :return: Пара JWT (access_token и refresh_token)
    """
    try:
        return await AuthController.login(form.username,form.password,db)
    except Exception as exc:
        raise controller_http_error(exc)

@router.post("/refresh",response_model=TokenResponse,summary="Обновить пару токенов")
async def refresh_tokens(data:RefreshRequest,db:AsyncSession=Depends(get_db)):
    """
    Обновить пару токенов
    :param data: Данные запроса с refresh_token
    :param db: SQLAlchemy сессия
    :return: Новая пара JWT (access_token и refresh_token)
    """
    try:
        return await AuthController.refresh_tokens(data.refresh_token,db)
    except Exception as exc:
        raise controller_http_error(exc)

async def get_current_user(token:str=Depends(oauth2_scheme),db:AsyncSession=Depends(get_db))->User:
    """
    Получить текущего пользователя из токена
    :param token: JWT access_token
    :param db: SQLAlchemy сессия
    :return: Объект пользователя
    """
    try:
        return await AuthController.get_current_user(token,db)
    except Exception as exc:
        raise controller_http_error(exc)

@router.get("/me",response_model=UserRead,summary="Текущий пользователь")
async def get_me(user:User=Depends(get_current_user)):
    """
    Получить текущего пользователя из токена
    :param user: Объект пользователя
    :return: Объект пользователя
    """
    return user

@router.post("/users",response_model=UserRead,status_code=status.HTTP_201_CREATED,summary="Создать пользователя (только admin)")
async def create_user(data:UserCreate,db:AsyncSession=Depends(get_db),admin:User=Depends(get_current_user)):
    """
    Создать пользователя
    :param data: Данные для создания пользователя
    :param db: SQLAlchemy сессия
    :param admin: Объект администратора
    :return: Объект созданного пользователя
    """
    try:
        if not (await AuthController.get_user_roles(admin,db)).intersection({"admin","администратор"}):
            raise ForbiddenError("Создавать пользователей может только администратор")
        return await AuthController.create_user(data,db)
    except Exception as exc:
        raise controller_http_error(exc)

def require_roles(*allowed_roles:str):
    """
    Декоратор для проверки ролей пользователя"""
    allowed={role.strip().lower() for role in allowed_roles}
    async def role_checker(user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db))->User:
        """
        Проверить роли пользователя
        :param user: Объект пользователя
        :param db: SQLAlchemy сессия
        :return: Объект пользователя, если роли соответствуют требованиям
        """
        try:
            if not (await AuthController.get_user_roles(user,db)).intersection(allowed):
                raise ForbiddenError("Недостаточно прав для выполнения операции")
            return user
        except Exception as exc:
            raise controller_http_error(exc)
    return role_checker

manager_or_admin=require_roles("manager","admin","менеджер","администратор")
waiter_or_manager=require_roles("waiter","manager","admin","официант","менеджер","администратор")
admin_only=require_roles("admin","администратор")


@router.post("/register",response_model=UserRead,status_code=status.HTTP_201_CREATED,summary="Регистрация пользователя (только admin)")
async def register(data:UserCreate,db:AsyncSession=Depends(get_db),admin:User=Depends(get_current_user)):
    
    """
    Зарегистрировать нового пользователя (только admin)
    :param data: Данные для регистрации пользователя
    :param db: SQLAlchemy сессия
    :param admin: Объект администратора
    :return: Объект зарегистрированного пользователя
    """
    try:
        if not (await AuthController.get_user_roles(admin,db)).intersection({"admin","администратор"}):
            raise ForbiddenError("Регистрировать пользователей может только администратор")
        return await AuthController.create_user(data,db)
    except Exception as exc:
        raise controller_http_error(exc)

@router.post("/logout",status_code=status.HTTP_204_NO_CONTENT,summary="Выход из системы")
async def logout(user:User=Depends(get_current_user)):
    """
    Выход из системы
    :param user: Объект пользователя
    :return: None
    """
    return None
