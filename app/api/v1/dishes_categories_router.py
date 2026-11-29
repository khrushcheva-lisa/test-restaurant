from fastapi import APIRouter,Depends,status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.schemas.dishes_schema import DishResponse
from app.schemas.dishes_categories_schema import CategoryCreate,CategoryUpdate,CategoryResponse
from app.api.v1.auth_router import manager_or_admin
from app.core.validation import PositiveID
from app.controllers.dishes_categories_controller import CategoryController
from app.api.v1.errors import controller_http_error

router=APIRouter(prefix="/dishes_categories",tags=["Dishes Categories"])
@router.get("/",response_model=list[CategoryResponse], summary="Получение списка категорий блюд")
async def get_categories(session:AsyncSession=Depends(get_db)):
    
    """
    Получение списка категорий блюд
    :param session: SQLAlchemy сессия
    :return: Список объектов категорий блюд
    """
    try:
        return await CategoryController.get_categories(session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/category/{category_id}/dishes",response_model=list[DishResponse], summary="Получение списка блюд категории")
async def get_category_dishes_all(category_id:PositiveID,session:AsyncSession=Depends(get_db)):
    """
    Получение списка блюд категории
    :param category_id: ID категории
    :param session: SQLAlchemy сессия
    :return: Список объектов блюд категории
    """
    try:
        return await CategoryController.get_category_dishes(category_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{category_id}",response_model=CategoryResponse, summary="Получение информации о категории блюд")
async def get_category_by_id(category_id:PositiveID,session:AsyncSession=Depends(get_db)):
    """
    Получение информации о категории блюд
    :param category_id: ID категории
    :param session: SQLAlchemy сессия
    :return: Объект категории блюд
    """
    try:
        return await CategoryController.get_category_by_id(category_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.post("/",response_model=CategoryResponse,status_code=status.HTTP_201_CREATED, summary="Создание новой категории блюд")
async def create_category(data:CategoryCreate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Создание новой категории блюд
    :param data: Данные для создания категории
    :param session: SQLAlchemy сессия
    :return: Объект созданной категории
    """
    try:
        return await CategoryController.create_category(data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{category_id}",response_model=CategoryResponse, summary="Обновление информации о категории блюд")
async def update_category(category_id:PositiveID,data:CategoryUpdate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации о категории блюд
    :param category_id: ID категории
    :param data: Данные для обновления категории
    :param session: SQLAlchemy сессия
    :return: Объект обновленной категории
    """
    try:
        return await CategoryController.update_category(category_id,data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{category_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление категории блюд")
async def delete_category(category_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление категории блюд
    :param category_id: ID категории
    :param session: SQLAlchemy сессия
    :return: None
    """
    try:
        await CategoryController.delete_category(category_id,session)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
