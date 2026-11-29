from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.errors import controller_http_error
from app.api.auth_router import manager_or_admin, waiter_or_manager
from app.schemas.order_items_schema import OrderItemCreate, OrderItemUpdate, OrderItemResponse
from app.controllers.order_items_controller import OrderItemController

router=APIRouter(prefix="/order-items",tags=["Order Items"])
@router.get("/",response_model=list[OrderItemResponse], summary="Получение списка всех позиций заказа")
async def get_items(db:AsyncSession=Depends(get_db)):
    """
    Получение списка всех позиций заказа
    """
    try:
        return await OrderItemController.get_all(db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.get("/{item_id}",response_model=OrderItemResponse, summary="Получение информации о позиции заказа")
async def get_item(item_id:PositiveID,db:AsyncSession=Depends(get_db)):
    """
    Получение информации о позиции заказа
    """
    try:
        return await OrderItemController.get_by_id(item_id,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.post("/",response_model=OrderItemResponse,status_code=status.HTTP_201_CREATED, summary="Создание новой позиции заказа")
async def create_item(data:OrderItemCreate,db:AsyncSession=Depends(get_db),_=Depends(waiter_or_manager)):
    """
    Создание новой позиции заказа
    """
    try:
        return await OrderItemController.create(data,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.patch("/{item_id}",response_model=OrderItemResponse, summary="Обновление информации о позиции заказа")
async def update_item(item_id:PositiveID,data:OrderItemUpdate,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации о позиции заказа
    """
    try:
        return await OrderItemController.update(item_id,data,db)
    except Exception as exc:
        raise controller_http_error(exc)
@router.delete("/{item_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление позиции заказа")
async def delete_item(item_id:PositiveID,db:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление позиции заказа
    """
    try:
        await OrderItemController.delete(item_id,db)
        return None
    except Exception as exc:
        raise controller_http_error(exc)
