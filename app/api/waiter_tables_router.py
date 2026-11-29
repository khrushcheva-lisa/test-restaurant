from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.errors import controller_http_error
from app.api.auth_router import manager_or_admin
from app.schemas.waiter_tables_schema import WaiterTableCreate, WaiterTableUpdate, WaiterTableResponse
from app.controllers.waiter_tables_controller import WaiterTableController

router = APIRouter(prefix="/waiter-tables", tags=["Waiter Tables"])

@router.get("/", response_model=list[WaiterTableResponse], summary="Получение списка всех назначений официантов на столы")
async def get_waiter_tables(db: AsyncSession = Depends(get_db)):
    """
    Получение списка всех назначений официантов на столы
    """
    try: 
        return await WaiterTableController.get_all(db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{assignment_id}", response_model=WaiterTableResponse, summary="Получение информации о назначении официанта на стол")
async def get_waiter_table_by_id(assignment_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение информации о назначении официанта на стол
    """
    try: 
        return await WaiterTableController.get_by_id(assignment_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=WaiterTableResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового назначения официанта на стол")
async def create_waiter_table(data: WaiterTableCreate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового назначения официанта на стол
    """
    try: 
        return await WaiterTableController.create(data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{assignment_id}", response_model=WaiterTableResponse, summary="Обновление информации о назначении официанта на стол")
async def update_waiter_table(assignment_id: PositiveID, data: WaiterTableUpdate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о назначении официанта на стол
    """
    try: 
        return await WaiterTableController.update(assignment_id, data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление назначения официанта на стол")
async def delete_waiter_table(assignment_id: PositiveID, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление назначения официанта на стол
    """
    try: 
        await WaiterTableController.delete(assignment_id, db)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
