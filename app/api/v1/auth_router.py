from fastapi import APIRouter, Depends, status, Cookie, Response
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.models.users_model import User
from app.controllers.auth_controller import AuthController
from app.schemas.auth_schema import LoginResponse, TokenResponse, RefreshRequest, UserCreate, UserRead
from app.api.v1.errors import controller_http_error
from app.controllers.exceptions import ForbiddenError, UnauthorizedError
from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS

router=APIRouter(prefix="/auth",tags=["Authentication"])
oauth2_scheme=OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

@router.post("/login",response_model=LoginResponse,summary="Вход и получение пары JWT")
async def login(response: Response, form:OAuth2PasswordRequestForm=Depends(), session:AsyncSession=Depends(get_db)):
    """
    Вход и получение пары JWT
    :param form: Данные формы с именем пользователя и паролем
    :param session: SQLAlchemy сессия
    :return: massage
    """
    try:
        tokens = await AuthController.login(
            form.username,
            form.password,
            session
        )
        response.set_cookie(
            key="access_token",
            value=tokens["access_token"],
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/"
        )
        response.set_cookie(
            key="refresh_token",
            value=tokens["refresh_token"],
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            path="/"
        )
        return {
            **tokens,
            "message": "Авторизация прошла успешно"
            }
    except Exception as exc:
        raise controller_http_error(exc)

@router.post("/refresh",response_model=TokenResponse,summary="Обновить пару токенов")
async def refresh_tokens(response: Response, data:RefreshRequest | None = None, refresh_cookie: str | None = Cookie(default=None, alias="refresh_token"), session:AsyncSession=Depends(get_db)):
    """
    Обновить пару токенов
    :param data: Данные запроса с refresh_token
    :param session: SQLAlchemy сессия
    :return: Новая пара JWT (access_token и refresh_token)
    """
    try:
        current_refresh = (data.refresh_token if data and data.refresh_token else refresh_cookie)
        if not current_refresh:
            raise UnauthorizedError("Refresh-токен отсутствует")
        tokens = await AuthController.refresh_tokens(
            current_refresh,
            session
        )
        response.set_cookie(
            key="access_token",
            value=tokens.access_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            path="/"
        )
        response.set_cookie(
            key="refresh_token",
            value=tokens.refresh_token,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
            path="/"
        )
        return tokens
    except Exception as exc:
        raise controller_http_error(exc)

async def get_current_user(token:str=Depends(oauth2_scheme),access_token: str | None = Cookie(default=None),session:AsyncSession=Depends(get_db))->User:
    """
    Получить текущего пользователя из токена
    :param token: JWT access_token
    :param session: SQLAlchemy сессия
    :return: Объект пользователя
    """
    try:
        current_token = token or access_token
        if not current_token:
            raise UnauthorizedError("Токен не предоставлен")
        return await AuthController.get_current_user(current_token,session)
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
async def create_user(data:UserCreate,session:AsyncSession=Depends(get_db),admin:User=Depends(get_current_user)):
    """
    Создать пользователя
    :param data: Данные для создания пользователя
    :param session: SQLAlchemy сессия
    :param admin: Объект администратора
    :return: Объект созданного пользователя
    """
    try:
        if not (await AuthController.get_user_roles(admin,session)).intersection({"admin","администратор"}):
            raise ForbiddenError("Создавать пользователей может только администратор")
        return await AuthController.create_user(data,session)
    except Exception as exc:
        raise controller_http_error(exc)

def require_roles(*allowed_roles:str):
    """
    Декоратор для проверки ролей пользователя"""
    allowed={role.strip().lower() for role in allowed_roles}
    async def role_checker(user:User=Depends(get_current_user),session:AsyncSession=Depends(get_db))->User:
        """
        Проверить роли пользователя
        :param user: Объект пользователя
        :param session: SQLAlchemy сессия
        :return: Объект пользователя, если роли соответствуют требованиям
        """
        try:
            if not (await AuthController.get_user_roles(user,session)).intersection(allowed):
                raise ForbiddenError("Недостаточно прав для выполнения операции")
            return user
        except Exception as exc:
            raise controller_http_error(exc)
    return role_checker

manager_or_admin=require_roles("manager","admin","менеджер","администратор")
waiter_or_manager=require_roles("waiter","manager","admin","официант","менеджер","администратор")
admin_only=require_roles("admin","администратор")


@router.post("/register",response_model=UserRead,status_code=status.HTTP_201_CREATED,summary="Регистрация пользователя (только admin)")
async def register(data:UserCreate,session:AsyncSession=Depends(get_db),admin:User=Depends(get_current_user)):
    
    """
    Зарегистрировать нового пользователя (только admin)
    :param data: Данные для регистрации пользователя
    :param session: SQLAlchemy сессия
    :param admin: Объект администратора
    :return: Объект зарегистрированного пользователя
    """
    try:
        if not (await AuthController.get_user_roles(admin,session)).intersection({"admin","администратор"}):
            raise ForbiddenError("Регистрировать пользователей может только администратор")
        return await AuthController.create_user(data,session)
    except Exception as exc:
        raise controller_http_error(exc)

@router.post("/logout",summary="Выход из аккаунта")
async def logout(response: Response, token: str | None = Depends(oauth2_scheme), access_token: str | None = Cookie(default=None),refresh_token: str | None = Cookie(default=None),session: AsyncSession = Depends(get_db)):
    """
    Выход пользователя из аккаунта.
    Отзывает текущую сессию и удаляет токены из cookie.
    :param response: Объект ответа FastAPI
    :param access_token: JWT access_token из cookie
    :param refresh_token: JWT refresh_token из cookie
    :param session: SQLAlchemy сессия
    :return: Сообщение об успешном выходе
    """
    try:
        await AuthController.logout(
            access_token=token or access_token,
            refresh_token=refresh_token,
            session=session
        )
        response.delete_cookie(
            key="access_token",
            path="/",
            httponly=True,
            secure=False,
            samesite="lax"
        )
        response.delete_cookie(
            key="refresh_token",
            path="/",
            httponly=True,
            secure=False,
            samesite="lax"
        )
        return {"message": "Выход из аккаунта успешно выполнен"}
    except Exception as exc:
        raise controller_http_error(exc)
