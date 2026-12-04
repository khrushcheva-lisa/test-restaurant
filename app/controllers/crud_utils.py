from sqlmodel import select
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

async def get_all(session, model, operation):
    """
    Получает все записи указанной модели из базы данных.
    :param session: Асинхронная сессия базы данных.
    :param model: Модель SQLAlchemy, для которой нужно получить все записи.
    :param operation: Описание операции для логирования ошибок.
    :return: Список всех записей указанной модели.
    """
    try:
        result = await session.exec(select(model))
        return result.all()
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)

async def get_one(session, model, item_id, operation, label):
    """
    Получает одну запись указанной модели по ID из базы данных.
    :param session: Асинхронная сессия базы данных.
    :param model: Модель SQLAlchemy, для которой нужно получить запись.
    :param item_id: ID записи, которую нужно получить.
    :param operation: Описание операции для логирования ошибок.
    :param label: Название модели для формирования сообщения об ошибке.
    :return: Запись указанной модели с указанным ID.
    :raises NotFoundError: Если запись с указанным ID не найдена.
    """
    try:
        item = await session.get(model, item_id)
        if item is None:
            suffix = "не найдена" if label in {"Категория", "Связь блюда с ингредиентом", "Позиция заказа", "Назначение"} else "не найден"
            raise NotFoundError(f"{label} с указанным ID {suffix}")
        return item
    except NotFoundError:
        raise
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)

async def create_one(session, model, data, operation):
    """
    Создает новую запись указанной модели в базе данных.
    :param session: Асинхронная сессия базы данных.
    :param model: Модель SQLAlchemy, для которой нужно создать запись.
    :param data: Данные для создания новой записи.
    :param operation: Описание операции для логирования ошибок.
    :return: Созданная запись указанной модели.
    """
    try:
        item = model(**data.model_dump(exclude_unset=True))
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)

async def update_one(session, model, item_id, data, operation, label):
    """
    Обновляет существующую запись указанной модели в базе данных.
    :param session: Асинхронная сессия базы данных.
    :param model: Модель SQLAlchemy, для которой нужно обновить запись.
    :param item_id: ID записи, которую нужно обновить.
    :param data: Данные для обновления записи.
    :param operation: Описание операции для логирования ошибок.
    :param label: Название модели для формирования сообщения об ошибке.
    :return: Обновленная запись указанной модели.
    :raises NotFoundError: Если запись с указанным ID не найдена.
    """
    try:
        item = await session.get(model, item_id)
        if item is None:
            suffix = "не найдена" if label in {"Категория", "Связь блюда с ингредиентом", "Позиция заказа", "Назначение"} else "не найден"
            raise NotFoundError(f"{label} с указанным ID {suffix}")
        for field, value in data.model_dump(exclude_unset=True, exclude_none=True).items():
            setattr(item, field, value)
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item
    except NotFoundError:
        raise
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)

async def delete_one(session, model, item_id, operation, label):
    """
    Удаляет существующую запись указанной модели из базы данных.
    :param session: Асинхронная сессия базы данных.
    :param model: Модель SQLAlchemy, для которой нужно удалить запись.
    :param item_id: ID записи, которую нужно удалить.
    :param operation: Описание операции для логирования ошибок.
    :param label: Название модели для формирования сообщения об ошибке.
    :raises NotFoundError: Если запись с указанным ID не найдена.
    """
    try:
        item = await session.get(model, item_id)
        if item is None:
            suffix = "не найдена" if label in {"Категория", "Связь блюда с ингредиентом", "Позиция заказа", "Назначение"} else "не найден"
            raise NotFoundError(f"{label} с указанным ID {suffix}")
        await session.delete(item)
        await session.commit()
    except NotFoundError:
        raise
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)
