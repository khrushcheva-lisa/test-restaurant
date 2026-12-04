from datetime import datetime, timedelta, timezone
from typing import Any

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from jose import JWTError, jwt

import hashlib
import secrets
import hmac

from app.core.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS

_password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    """
    Возвращает Argon2-хеш. Исходный пароль в БД не сохраняется.
    :param password: Исходный пароль
    :return: Argon2-хеш пароля
    """
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """
    Проверяет пароль по хешу. Возвращает True, если пароль совпадает с хешем.
    :param password: Исходный пароль
    :param password_hash: Хеш пароля
    :return: True, если пароль совпадает с хешем, иначе False
    """
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def _create_token(subject: str, token_type: str, expires_delta: timedelta) -> str:
    """
    Создает JWT токен с указанным subject, типом и временем жизни.
    :param subject: ID пользователя
    :param token_type: Тип токена
    :param expires_delta: Время жизни токена
    :return: JWT токен
    """
    if len(SECRET_KEY) < 32:
        raise RuntimeError("SECRET_KEY должен быть задан в .env и содержать не менее 32 символов")
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def create_access_token(user_id: int) -> str:
    """
    Создает JWT access токен с указанным user_id и временем жизни ACCESS_TOKEN_EXPIRE_MINUTES.
    :param user_id: ID пользователя
    :return: JWT access токен
    """
    return _create_token(str(user_id), "access", timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))


def create_refresh_token(user_id: int) -> str:
    """
    Создает JWT refresh токен с указанным user_id и временем жизни REFRESH_TOKEN_EXPIRE_DAYS.
    :param user_id: ID пользователя
    :return: JWT refresh токен
    """
    return _create_token(str(user_id), "refresh", timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))


def decode_token(token: str, expected_type: str = "access") -> dict[str, Any] | None:
    """
    Декодирует JWT токен и проверяет его тип.
    :param token: JWT токен
    :param expected_type: Ожидаемый тип токена
    :return: Декодированный payload токена или None
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != expected_type or not payload.get("sub"):
            return None
        return payload
    except (JWTError, ValueError):
        return None

def generate_token() -> str:
    """
    Создание криптографически случайного токена.
    :return: Случайный токен
    """
    return secrets.token_urlsafe(64)


def hash_token(token: str) -> str:
    """
    Получение SHA-256 хеша токена.
    :param token: Токен
    :return: Хеш токена
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_token(token: str, token_hash: str) -> bool:
    """
    Сравнение токена с сохранённым хешем.
    :param token: Токен
    :param token_hash: Хеш токена
    :return: True, если токены совпадают, иначе False
    """
    return hmac.compare_digest(
        hash_token(token),
        token_hash
    )

def debug_token(token: str):
    try:
        payload = jwt.decode(
            token.strip(),
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"verify_exp": False}
        )

        print("Тип токена:", payload.get("type"))
        print("Есть sub:", bool(payload.get("sub")))
        print("Есть exp:", bool(payload.get("exp")))

        return payload

    except Exception as exc:
        print("Ошибка декодирования JWT:", type(exc).__name__, str(exc))
        return None