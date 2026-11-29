from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.errors import controller_http_error
from app.api.auth_router import manager_or_admin
from app.schemas.tables_schema import TableCreate, TableUpdate, TableResponse
from app.controllers.tables_controller import TableController

router = APIRouter(prefix="/tables", tags=["Tables"])

@router.get("/", response_model=list[TableResponse], summary="Получение списка всех столов")
async def get_tables(db: AsyncSession = Depends(get_db)):
    """
    Получение списка всех столов"""
    try: 
        return await TableController.get_all(db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/free", response_model=list[TableResponse], summary="Получение списка свободных столов")
async def get_free_tables(db: AsyncSession = Depends(get_db)):
    """
    Получение списка свободных столов
    """
    try: 
        return await TableController.get_free(db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{table_id}", response_model=TableResponse, summary="Получение информации о столе")
async def get_table_by_id(table_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение информации о столе
    """
    try: 
        return await TableController.get_by_id(table_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=TableResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового стола")
async def create_table(data: TableCreate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового стола
    """
    try: 
        return await TableController.create(data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{table_id}", response_model=TableResponse, summary="Обновление информации о столе")
async def update_table(table_id: PositiveID, data: TableUpdate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о столе
    """
    try: 
        return await TableController.update(table_id, data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{table_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление стола")
async def delete_table(table_id: PositiveID, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление стола
    """
    try: 
        await TableController.delete(table_id, db)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
