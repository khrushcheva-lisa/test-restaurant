from fastapi import APIRouter,Depends,status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.schemas.dishes_schema import DishResponse
from app.schemas.ingredients_schema import IngredientCreate,IngredientUpdate,IngredientResponse
from app.api.v1.auth_router import manager_or_admin
from app.core.validation import PositiveID
from app.controllers.ingredients_controller import IngredientController
from app.api.v1.errors import controller_http_error

router=APIRouter(prefix="/ingredients",tags=["Ingredients"])
@router.get("/",response_model=list[IngredientResponse], summary="Получение списка ингредиентов")
async def get_ingredients(session: AsyncSession = Depends(get_db)):
    """
    Получение списка ингредиентов
    :param session: SQLAlchemy сессия
    :return: Список объектов ингредиентов
    """
    try:
        return await IngredientController.get_ingredients(session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{ingredient_id}/dishes",response_model=list[DishResponse], summary="Получение списка блюд, использующих ингредиент")
async def get_dishes_by_ingredient(ingredient_id:PositiveID,session:AsyncSession=Depends(get_db)):
    """
    Получение списка блюд, использующих ингредиент
    :param ingredient_id: ID ингредиента
    :param session: SQLAlchemy сессия
    :return: Список объектов блюд, использующих ингредиент
    """
    try:
        return await IngredientController.get_dishes_by_ingredient(ingredient_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{ingredient_id}",response_model=IngredientResponse, summary="Получение информации об ингредиенте")
async def get_ingredient_by_id(ingredient_id:PositiveID,session:AsyncSession=Depends(get_db)):
    """
    Получение информации об ингредиенте
    :param ingredient_id: ID ингредиента
    :param session: SQLAlchemy сессия
    :return: Объект ингредиента
    """
    try:
        return await IngredientController.get_ingredient_by_id(ingredient_id,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.post("/",response_model=IngredientResponse,status_code=status.HTTP_201_CREATED, summary="Создание нового ингредиента")
async def create_ingredient(data:IngredientCreate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Создание нового ингредиента
    :param data: Данные для создания ингредиента
    :param session: SQLAlchemy сессия
    :return: Объект созданного ингредиента
    """
    try:
        return await IngredientController.create_ingredient(data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{ingredient_id}",response_model=IngredientResponse, summary="Обновление информации об ингредиенте")
async def update_ingredient(ingredient_id:PositiveID,data:IngredientUpdate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации об ингредиенте
    :param ingredient_id: ID ингредиента
    :param data: Данные для обновления ингредиента
    :param session: SQLAlchemy сессия   
    :return: Объект обновленного ингредиента
    """
    try:
        return await IngredientController.update_ingredient(ingredient_id,data,session)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{ingredient_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление ингредиента")
async def delete_ingredient(ingredient_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление ингредиента
    :param ingredient_id: ID ингредиента
    :param session: SQLAlchemy сессия
    :return: None
    """
    try:
        await IngredientController.delete_ingredient(ingredient_id,session)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
