import asyncio
import logging
from sqlmodel import select
from app.models.users_model import User
from app.models.roles_model import Role
from app.models.users_roles_model import UserRole
from app.models.employees_model import Employee
from app.core.security import hash_password, create_access_token, create_refresh_token, decode_token, verify_password
from app.controllers.exceptions import NotFoundError, ConflictError, UnauthorizedError
from app.controllers.utils import rollback_and_raise
from app.schemas.auth_schema import TokenResponse, UserCreate

logger = logging.getLogger(__name__)

class AuthController:
    @staticmethod
    async def login(username: str, password: str, session):
        try:
            result = await session.exec(select(User).where(User.login == username))
            user = result.first()
            password_valid = await asyncio.to_thread(
                verify_password, password, user.password_hash
            ) if user is not None else False
            if user is None or not user.is_active or not password_valid:
                raise UnauthorizedError("Неверный логин или пароль")
            return TokenResponse(
                access_token=create_access_token(user.user_id),
                refresh_token=create_refresh_token(user.user_id)
            )
        except UnauthorizedError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "вход пользователя")

    @staticmethod
    async def refresh_tokens(refresh_token: str, session):
        try:
            payload = decode_token(refresh_token, expected_type="refresh")
            if payload is None:
                raise UnauthorizedError("Недействительный или просроченный refresh-токен")
            try:
                user_id = int(payload["sub"])
            except (ValueError, TypeError, KeyError):
                raise UnauthorizedError("Некорректный refresh-токен")
            user = await session.get(User, user_id)
            if user is None or not user.is_active:
                raise UnauthorizedError("Пользователь не найден или заблокирован")
            return TokenResponse(
                access_token=create_access_token(user.user_id),
                refresh_token=create_refresh_token(user.user_id)
            )
        except UnauthorizedError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "обновление токенов")

    @staticmethod
    async def get_current_user(token: str, session):
        try:
            payload = decode_token(token, expected_type="access")
            if payload is None:
                raise UnauthorizedError("Недействительный или просроченный токен")
            try:
                user_id = int(payload["sub"])
            except (ValueError, TypeError, KeyError):
                raise UnauthorizedError("Некорректный токен")
            user = await session.get(User, user_id)
            if user is None or not user.is_active:
                raise UnauthorizedError("Пользователь не найден или заблокирован")
            return user
        except UnauthorizedError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "проверка токена")

    @staticmethod
    async def get_user_roles(user: User, session) -> set[str]:
        try:
            result = await session.exec(
                select(Role.name)
                .join(UserRole, UserRole.role_id == Role.role_id)
                .where(UserRole.user_id == user.user_id)
            )
            return {name.strip().lower() for name in result.all()}
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение ролей пользователя")

    @staticmethod
    async def create_user(data: UserCreate, session):
        try:
            result = await session.exec(select(User).where(User.login == data.login))
            if result.first() is not None:
                raise ConflictError("Пользователь с таким логином уже существует")
            if data.employee_id is not None and await session.get(Employee, data.employee_id) is None:
                raise NotFoundError("Сотрудник с указанным ID не найден")
            role = await session.get(Role, data.role_id)
            if role is None:
                raise NotFoundError("Роль с указанным ID не найдена")
            password_hash = await asyncio.to_thread(hash_password, data.password)
            user = User(
                login=data.login,
                password_hash=password_hash,
                employee_id=data.employee_id
            )
            session.add(user)
            await session.flush()
            session.add(UserRole(user_id=user.user_id, role_id=role.role_id))
            await session.commit()
            await session.refresh(user)
            return user
        except (ConflictError, NotFoundError):
            await session.rollback()
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "создание пользователя")
