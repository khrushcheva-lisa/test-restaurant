from sqlmodel import select
from app.controllers.exceptions import NotFoundError
from app.controllers.utils import rollback_and_raise

async def get_all(session, model, operation):
    try:
        result = await session.exec(select(model))
        return result.all()
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)

async def get_one(session, model, item_id, operation, label):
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
    try:
        item = model(**data.model_dump(exclude_unset=True))
        session.add(item)
        await session.commit()
        await session.refresh(item)
        return item
    except Exception as exc:
        await rollback_and_raise(session, exc, operation)

async def update_one(session, model, item_id, data, operation, label):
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
