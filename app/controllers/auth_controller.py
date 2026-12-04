import asyncio
import logging
from sqlmodel import select
from sqlalchemy import or_
from app.models.users_model import User
from app.models.roles_model import Role
from app.models.users_roles_model import UserRole
from app.models.employees_model import Employee
from app.core.security import hash_password, create_access_token, create_refresh_token, decode_token, verify_password
from app.controllers.exceptions import NotFoundError, ConflictError, UnauthorizedError
from app.controllers.utils import rollback_and_raise
from app.schemas.auth_schema import TokenResponse, UserCreate
from datetime import datetime, timezone, timedelta
from app.models.users_sessions_model import UserSession
from app.core.security import hash_token, debug_token
from app.core.config import (ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS)

logger = logging.getLogger(__name__)

class AuthController:
    @staticmethod
    async def login(username: str,password: str,session):
        """
        Вход и получение пары JWT
        :param username: Логин пользователя
        :param password: Пароль пользователя
        :param session: SQLAlchemy сессия
        :return: Пара JWT (access_token и refresh_token)
        """
        try:
            result = await session.exec(select(User).where(User.login == username))
            user = result.first()
            if user is not None:
                password_valid = await asyncio.to_thread(
                    verify_password,
                    password,
                    user.password_hash
                )
            else:
                password_valid = False
            if user is None:
                raise UnauthorizedError("Неверный логин или пароль")
            if not user.is_active:
                raise UnauthorizedError("Неверный логин или пароль")
            if not password_valid:
                raise UnauthorizedError("Неверный логин или пароль")
            access_token = create_access_token(user.user_id)
            refresh_token = create_refresh_token(user.user_id)
            now = datetime.now(timezone.utc)
            user_session = UserSession(
                user_id=user.user_id,
                access_token_hash=hash_token(access_token),
                refresh_token_hash=hash_token(refresh_token),
                access_expires_at=now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
                refresh_expires_at=now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
            )
            session.add(user_session)
            await session.commit()
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer"
                }
        except UnauthorizedError:
            raise
        except Exception as exc:
            await rollback_and_raise(session,exc,"вход пользователя")

    @staticmethod
    async def refresh_tokens(refresh_token: str, session):
        """
        Обновление пары токенов (access_token и refresh_token) с использованием refresh_token.
        :param refresh_token: Refresh токен
        :param session: SQLAlchemy сессия
        :return: Новая пара JWT (access_token и refresh_token)
        """
        try:
            print("Получен refresh-токен:", bool(refresh_token))
            print("Длина токена:", len(refresh_token) if refresh_token else 0)
            debug_token(refresh_token)
            payload = decode_token(refresh_token, expected_type="refresh")
            if payload is None:
                raise UnauthorizedError("Недействительный или просроченный refresh-токен")
            try:
                user_id = int(payload["sub"])
            except (ValueError, TypeError, KeyError):
                raise UnauthorizedError("Некорректный refresh-токен")
            now = datetime.now(timezone.utc)
            result = await session.exec(
                select(UserSession).where(
                    UserSession.refresh_token_hash == hash_token(refresh_token),
                    UserSession.user_id == user_id,
                    UserSession.revoked_at.is_(None),
                    UserSession.refresh_expires_at > now
                )
            )
            user_session = result.first()
            if user_session is None:
                raise UnauthorizedError(
                    "Сессия недействительна или завершена"
                )
            user = await session.get(User, user_id)
            if user is None or not user.is_active:
                raise UnauthorizedError("Пользователь не найден или заблокирован")
            new_access = create_access_token(user_id)
            new_refresh = create_refresh_token(user_id)
            user_session.access_token_hash = hash_token(new_access)
            user_session.refresh_token_hash = hash_token(new_refresh)
            user_session.access_expires_at = (
                now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
            )
            user_session.refresh_expires_at = (
                now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
            )
            session.add(user_session)
            await session.commit()
            return TokenResponse(
                access_token=new_access,
                refresh_token=new_refresh,
                token_type="bearer",
                message="Токены успешно обновлены"
            )
        except UnauthorizedError:
            raise
        except Exception as exc:
            await rollback_and_raise(session, exc, "обновление токенов")

    @staticmethod
    async def get_current_user(token: str, session):
        """
        Получение текущего пользователя из access_token.
        :param token: JWT access_token
        :param session: SQLAlchemy сессия
        :return: Объект пользователя
        """
        try:
            payload = decode_token(token, expected_type="access")
            if payload is None:
                raise UnauthorizedError("Недействительный или просроченный токен")
            try:
                user_id = int(payload["sub"])
            except (ValueError, TypeError, KeyError):
                raise UnauthorizedError("Некорректный токен")
            now = datetime.now(timezone.utc)
            result = await session.exec(
                select(UserSession)
                .where(
                    UserSession.user_id == user_id,
                    UserSession.access_token_hash == hash_token(token),
                    UserSession.revoked_at.is_(None),
                    UserSession.access_expires_at > now
                )
            )
            user_session = result.first()
            if user_session is None:
                raise UnauthorizedError("Токен не найден или был отозван")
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
        """
        Получение ролей пользователя.
        :param user: Объект пользователя
        :param session: SQLAlchemy сессия
        :return: Множество ролей пользователя
        """
        try:
            result = await session.exec(select(Role.name).join(UserRole, UserRole.role_id == Role.role_id).where(UserRole.user_id == user.user_id))
            return {name.strip().lower() for name in result.all()}
        except Exception as exc:
            await rollback_and_raise(session, exc, "получение ролей пользователя")

    @staticmethod
    async def create_user(data: UserCreate, session):
        """
        Создание нового пользователя.
        :param data: Данные для создания пользователя
        :param session: SQLAlchemy сессия
        :return: Объект созданного пользователя
        """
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

    @staticmethod
    async def logout(access_token: str | None, refresh_token: str | None, session):
        """
        Выход пользователя и аннулирование токенов.
        :param access_token: JWT access_token
        :param refresh_token: JWT refresh_token
        :param session: SQLAlchemy сессия
        :return: Сообщение об успешном выходе
        """
        try:
            if access_token is None and refresh_token is None:
                return {"message": "Выход выполнен успешно"}
            conditions = []
            if access_token is not None:
                access_token_hash = hash_token(access_token)
                conditions.append(UserSession.access_token_hash == access_token_hash)
            if refresh_token is not None:
                refresh_token_hash = hash_token(refresh_token)
                conditions.append(UserSession.refresh_token_hash == refresh_token_hash)
            result = await session.exec(select(UserSession).where(or_(*conditions)))
            user_session = result.first()
            if user_session is not None:
                if user_session.revoked_at is None:
                    user_session.revoked_at = datetime.now(timezone.utc)
                    session.add(user_session)
                    await session.commit()
            return {"message": "Выход выполнен успешно"}
        except Exception as exc:
            await rollback_and_raise(session,exc,"выход пользователя")
