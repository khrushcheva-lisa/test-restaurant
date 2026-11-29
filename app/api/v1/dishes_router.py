from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.schemas.dishes_schema import DishCreate,DishUpdate,DishResponse
from app.api.v1.auth_router import manager_or_admin
from app.core.validation import PositiveID
from app.controllers.dishes_controller import DishController
from app.api.v1.errors import controller_http_error

router=APIRouter(prefix="/dishes",tags=["Dishes"])
@router.get("/",response_model=list[DishResponse], summary="Получение списка блюд")
async def get_dishes(session:AsyncSession=Depends(get_db)):
    """
    Получение списка блюд
    :param session: SQLAlchemy сессия
    :return: Список объектов блюд
    """
    try:
        return await DishController.get_dishes(session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/category/{category_id}",response_model=list[DishResponse], summary="Получение списка блюд по категории")
async def get_dishes_by_category(category_id:PositiveID,session:AsyncSession=Depends(get_db)):
    """
    Получение списка блюд по категории
    :param category_id: ID категории
    :param session: SQLAlchemy сессия
    :return: Список объектов блюд категории
    """
    try:
        return await DishController.get_dishes_by_category(category_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{dish_id}",response_model=DishResponse, summary="Получение информации о блюде")
async def get_dish_by_id(dish_id:PositiveID,session:AsyncSession=Depends(get_db)):
    """
    Получение информации о блюде
    :param dish_id: ID блюда
    :param session: SQLAlchemy сессия
    :return: Объект блюда
    """
    try:
        return await DishController.get_dish_by_id(dish_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.post("/",response_model=DishResponse,status_code=status.HTTP_201_CREATED, summary="Создание нового блюда")
async def create_dish(data:DishCreate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Создание нового блюда
    :param data: Данные для создания блюда
    :param session: SQLAlchemy сессия
    :return: Объект созданного блюда
    """
    try:
        return await DishController.create_dish(data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{dish_id}",response_model=DishResponse, summary="Обновление информации о блюде")
async def update_dish(dish_id:PositiveID,data:DishUpdate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации о блюде
    :param dish_id: ID блюда
    :param data: Данные для обновления блюда
    :param session: SQLAlchemy сессия
    :return: Объект обновленного блюда
    """
    try:
        return await DishController.update_dish(dish_id,data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{dish_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление блюда")
async def delete_dish(dish_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление блюда
    :param dish_id: ID блюда
    :param session: SQLAlchemy сессия
    :return: None
    """
    try:
        await DishController.delete_dish(dish_id,session)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
