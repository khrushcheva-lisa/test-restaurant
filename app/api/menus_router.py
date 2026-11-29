from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.errors import controller_http_error
from app.api.auth_router import manager_or_admin
from app.schemas.menus_schema import MenuCreate, MenuUpdate, MenuResponse
from app.schemas.dishes_schema import DishResponse
from app.controllers.menus_controller import MenuController

router = APIRouter(prefix="/menu", tags=["Menu"])

@router.get("/", response_model=list[MenuResponse], summary="Получение списка всех меню")
async def get_menus(db: AsyncSession = Depends(get_db)):
    """
    Получение списка всех меню
    """
    try: 
        return await MenuController.get_all(db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/active", response_model=list[MenuResponse], summary="Получение списка активных меню")
async def get_active_menu(db: AsyncSession = Depends(get_db)):
    """
    Получение списка активных меню
    """
    try: 
        return await MenuController.get_active(db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{menu_id}/dishes", response_model=list[DishResponse], summary="Получение списка блюд в меню")
async def get_menu_dishes(menu_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение списка блюд в меню
    """
    try: 
        return await MenuController.get_dishes(menu_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{menu_id}", response_model=MenuResponse, summary="Получение информации о меню")
async def get_menu_by_id(menu_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение информации о меню
    """
    try: 
        return await MenuController.get_by_id(menu_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=MenuResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового меню")
async def create_menu(data: MenuCreate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового меню
    """
    try: 
        return await MenuController.create(data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{menu_id}", response_model=MenuResponse, summary="Обновление информации о меню")
async def update_menu(menu_id: PositiveID, data: MenuUpdate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о меню
    """
    try: 
        return await MenuController.update(menu_id, data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление меню")
async def delete_menu(menu_id: PositiveID, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление меню
    """
    try: 
        await MenuController.delete(menu_id, db)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
