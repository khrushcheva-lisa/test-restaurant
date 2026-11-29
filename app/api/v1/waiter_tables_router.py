from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.errors import controller_http_error
from app.api.v1.auth_router import manager_or_admin
from app.schemas.waiter_tables_schema import WaiterTableCreate, WaiterTableUpdate, WaiterTableResponse
from app.controllers.waiter_tables_controller import WaiterTableController

router = APIRouter(prefix="/waiter-tables", tags=["Waiter Tables"])

@router.get("/", response_model=list[WaiterTableResponse], summary="Получение списка всех назначений официантов на столы")
async def get_waiter_tables(session: AsyncSession = Depends(get_db)):
    """
    Получение списка всех назначений официантов на столы
    :param session: SQLAlchemy сессия
    :return: Список объектов назначений официантов на столы
    """
    try: 
        return await WaiterTableController.get_all(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{assignment_id}", response_model=WaiterTableResponse, summary="Получение информации о назначении официанта на стол")
async def get_waiter_table_by_id(assignment_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о назначении официанта на стол
    :param assignment_id: ID назначения
    :param session: SQLAlchemy сессия
    :return: Объект назначения официанта на стол
    """
    try: 
        return await WaiterTableController.get_by_id(assignment_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=WaiterTableResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового назначения официанта на стол")
async def create_waiter_table(data: WaiterTableCreate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового назначения официанта на стол
    :param data: Данные для создания назначения
    :param session: SQLAlchemy сессия
    :return: Объект созданного назначения официанта на стол
    """
    try: 
        return await WaiterTableController.create(data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{assignment_id}", response_model=WaiterTableResponse, summary="Обновление информации о назначении официанта на стол")
async def update_waiter_table(assignment_id: PositiveID, data: WaiterTableUpdate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о назначении официанта на стол
    :param assignment_id: ID назначения
    :param data: Данные для обновления назначения
    :param session: SQLAlchemy сессия
    :return: Объект обновленного назначения официанта на стол
    """
    try: 
        return await WaiterTableController.update(assignment_id, data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление назначения официанта на стол")
async def delete_waiter_table(assignment_id: PositiveID, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление назначения официанта на стол
    :param assignment_id: ID назначения
    :param session: SQLAlchemy сессия
    :return: None
    """
    try: 
        await WaiterTableController.delete(assignment_id, session)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
