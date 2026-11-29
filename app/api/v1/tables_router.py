from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.errors import controller_http_error
from app.api.v1.auth_router import manager_or_admin
from app.schemas.tables_schema import TableCreate, TableUpdate, TableResponse
from app.controllers.tables_controller import TableController

router = APIRouter(prefix="/tables", tags=["Tables"])

@router.get("/", response_model=list[TableResponse], summary="Получение списка всех столов")
async def get_tables(session: AsyncSession = Depends(get_db)):
    """
    Получение списка всех столов
    param session: SQLAlchemy сессия
    return: Список объектов столов
    """
    try: 
        return await TableController.get_all(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/free", response_model=list[TableResponse], summary="Получение списка свободных столов")
async def get_free_tables(session: AsyncSession = Depends(get_db)):
    """
    Получение списка свободных столов
    param session: SQLAlchemy сессия
    return: Список объектов свободных столов
    """
    try: 
        return await TableController.get_free(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{table_id}", response_model=TableResponse, summary="Получение информации о столе")
async def get_table_by_id(table_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о столе
    param table_id: ID стола
    param session: SQLAlchemy сессия
    return: Объект стола
    """
    try: 
        return await TableController.get_by_id(table_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=TableResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового стола")
async def create_table(data: TableCreate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового стола
    param data: Данные для создания стола
    param session: SQLAlchemy сессия
    return: Объект созданного стола
    """
    try: 
        return await TableController.create(data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{table_id}", response_model=TableResponse, summary="Обновление информации о столе")
async def update_table(table_id: PositiveID, data: TableUpdate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о столе
    param table_id: ID стола
    param data: Данные для обновления стола
    param session: SQLAlchemy сессия
    return: Объект обновленного стола
    """
    try: 
        return await TableController.update(table_id, data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{table_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление стола")
async def delete_table(table_id: PositiveID, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление стола
    param table_id: ID стола
    param session: SQLAlchemy сессия
    return: None
    """
    try: 
        await TableController.delete(table_id, session)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
