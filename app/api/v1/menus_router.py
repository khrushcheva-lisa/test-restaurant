from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.errors import controller_http_error
from app.api.v1.auth_router import manager_or_admin
from app.schemas.menus_schema import MenuCreate, MenuUpdate, MenuResponse
from app.schemas.dishes_schema import DishResponse
from app.controllers.menus_controller import MenuController

router = APIRouter(prefix="/menu", tags=["Menu"])

@router.get("/", response_model=list[MenuResponse], summary="Получение списка всех меню")
async def get_menus(session: AsyncSession = Depends(get_db)):
    """
    Получение списка всех меню
    :param session: SQLAlchemy сессия
    :return: Список объектов меню
    """
    try: 
        return await MenuController.get_all(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/active", response_model=list[MenuResponse], summary="Получение списка активных меню")
async def get_active_menu(session: AsyncSession = Depends(get_db)):
    """
    Получение списка активных меню
    :param session: SQLAlchemy сессия
    :return: Список объектов активных меню
    """
    try: 
        return await MenuController.get_active(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{menu_id}/dishes", response_model=list[DishResponse], summary="Получение списка блюд в меню")
async def get_menu_dishes(menu_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение списка блюд в меню
    :param menu_id: ID меню
    :param session: SQLAlchemy сессия
    :return: Список объектов блюд в меню
    """
    try: 
        return await MenuController.get_dishes(menu_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{menu_id}", response_model=MenuResponse, summary="Получение информации о меню")
async def get_menu_by_id(menu_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о меню
    :param menu_id: ID меню
    :param session: SQLAlchemy сессия
    :return: Объект меню
    """
    try: 
        return await MenuController.get_by_id(menu_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=MenuResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового меню")
async def create_menu(data: MenuCreate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового меню
    :param data: Данные для создания меню
    :param session: SQLAlchemy сессия
    :return: Объект созданного меню
    """
    try: 
        return await MenuController.create(data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{menu_id}", response_model=MenuResponse, summary="Обновление информации о меню")
async def update_menu(menu_id: PositiveID, data: MenuUpdate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о меню
    :param menu_id: ID меню
    :param data: Данные для обновления меню
    :param session: SQLAlchemy сессия
    :return: Объект обновленного меню
    """
    try: 
        return await MenuController.update(menu_id, data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление меню")
async def delete_menu(menu_id: PositiveID, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление меню
    :param menu_id: ID меню
    :param session: SQLAlchemy сессия
    :return: None
    """
    try: 
        await MenuController.delete(menu_id, session)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)
