from fastapi import APIRouter,Depends,status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.schemas.dishes_schema import DishResponse
from app.schemas.ingredients_schema import IngredientCreate,IngredientUpdate,IngredientResponse
from app.api.auth_router import manager_or_admin
from app.core.validation import PositiveID
from app.controllers.ingredients_controller import IngredientController
from app.api.errors import controller_http_error

router=APIRouter(prefix="/ingredients",tags=["Ingredients"])
@router.get("/",response_model=list[IngredientResponse], summary="Получение списка ингредиентов")
async def get_ingredients(db:AsyncSession=Depends(get_db)):
    """
    Получение списка ингредиентов
    """
    try:
        return await IngredientController.get_ingredients(db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{ingredient_id}/dishes",response_model=list[DishResponse], summary="Получение списка блюд, использующих ингредиент")
async def get_dishes_by_ingredient(ingredient_id:PositiveID,db:AsyncSession=Depends(get_db)):
    """
    Получение списка блюд, использующих ингредиент
    """
    try:
        return await IngredientController.get_dishes_by_ingredient(ingredient_id,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{ingredient_id}",response_model=IngredientResponse, summary="Получение информации об ингредиенте")
async def get_ingredient_by_id(ingredient_id:PositiveID,db:AsyncSession=Depends(get_db)):
    """
    Получение информации об ингредиенте
    """
    try:
        return await IngredientController.get_ingredient_by_id(ingredient_id,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.post("/",response_model=IngredientResponse,status_code=status.HTTP_201_CREATED, summary="Создание нового ингредиента")
async def create_ingredient(data:IngredientCreate,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Создание нового ингредиента
    """
    try:
        return await IngredientController.create_ingredient(data,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{ingredient_id}",response_model=IngredientResponse, summary="Обновление информации об ингредиенте")
async def update_ingredient(ingredient_id:PositiveID,data:IngredientUpdate,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации об ингредиенте
    """
    try:
        return await IngredientController.update_ingredient(ingredient_id,data,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{ingredient_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление ингредиента")
async def delete_ingredient(ingredient_id:PositiveID,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление ингредиента
    """
    try:
        await IngredientController.delete_ingredient(ingredient_id,db)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
