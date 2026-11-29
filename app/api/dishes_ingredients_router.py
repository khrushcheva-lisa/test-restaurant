from fastapi import APIRouter,Depends,status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.schemas.dishes_ingredients_schema import DishIngredientCreate,DishIngredientUpdate,DishIngredientResponse
from app.api.auth_router import manager_or_admin
from app.core.validation import PositiveID
from app.controllers.dishes_ingredients_controller import DishIngredientController
from app.api.errors import controller_http_error

router=APIRouter(prefix="/dishes_ingredients",tags=["Dishes Ingredients"])
@router.get("/",response_model=list[DishIngredientResponse], summary="Получение списка ингредиентов блюд")
async def get_dishes_ingredients(db:AsyncSession=Depends(get_db)):
    """
    Получение списка ингредиентов блюд"""
    try:
        return await DishIngredientController.get_all(db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{dish_ingredient_id}",response_model=DishIngredientResponse, summary="Получение информации об ингредиенте блюда")
async def get_dish_ingredient_by_id(dish_ingredient_id:PositiveID,db:AsyncSession=Depends(get_db)):
    """
    Получение информации об ингредиенте блюда
    """
    try:
        return await DishIngredientController.get_by_id(dish_ingredient_id,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.post("/",response_model=DishIngredientResponse,status_code=status.HTTP_201_CREATED, summary="Создание нового ингредиента блюда")
async def create_dish_ingredient(data:DishIngredientCreate,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Создание нового ингредиента блюда
    """
    try:
        return await DishIngredientController.create(data,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{dish_ingredient_id}",response_model=DishIngredientResponse, summary="Обновление информации об ингредиенте блюда")
async def update_dish_ingredient(dish_ingredient_id:PositiveID,data:DishIngredientUpdate,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации об ингредиенте блюда
    """
    try:
        return await DishIngredientController.update(dish_ingredient_id,data,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{dish_ingredient_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление ингредиента блюда")
async def delete_dish_ingredient(dish_ingredient_id:PositiveID,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление ингредиента блюда
    """
    try:
        await DishIngredientController.delete(dish_ingredient_id,db)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
