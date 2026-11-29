from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.errors import controller_http_error
from app.api.auth_router import manager_or_admin, waiter_or_manager
from app.schemas.orders_schema import OrderCreate, OrderUpdate, OrderResponse
from app.controllers.orders_controller import OrderController
from app.controllers.order_items_controller import OrderItemController
from app.schemas.order_items_schema import OrderItemResponse

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.get("/", response_model=list[OrderResponse], summary="Получение списка всех заказов")
async def get_orders(db: AsyncSession = Depends(get_db)):
    """
    Получение списка всех заказов
    """
    try: 
        return await OrderController.get_all(db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/client/{client_id}", response_model=list[OrderResponse], summary="Получение заказов клиента")
async def get_client_orders(client_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение заказов клиента
    """
    try: 
        return await OrderController.by_client(client_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/waiter/{waiter_id}", response_model=list[OrderResponse], summary="Получение заказов официанта")
async def get_waiter_orders(waiter_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение заказов официанта
    """
    try: 
        return await OrderController.by_waiter(waiter_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/table/{table_id}", response_model=list[OrderResponse], summary="Получение заказов по столу")
async def get_table_orders(table_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение заказов по столу
    """
    try: 
        return await OrderController.by_table(table_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{order_id}", response_model=OrderResponse, summary="Получение информации о заказе")
async def get_order_by_id(order_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение информации о заказе
    """
    try: 
        return await OrderController.get_by_id(order_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового заказа")
async def create_order(data: OrderCreate, db: AsyncSession = Depends(get_db), _=Depends(waiter_or_manager)):
    """
    Создание нового заказа
    """
    try: 
        return await OrderController.create(data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{order_id}", response_model=OrderResponse, summary="Обновление информации о заказе")
async def update_order(order_id: PositiveID, data: OrderUpdate, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о заказе
    """
    try: 
        return await OrderController.update(order_id, data, db)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление заказа")
async def delete_order(order_id: PositiveID, db: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление заказа
    """
    try: 
        await OrderController.delete(order_id, db)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)


@router.get("/{order_id}/dishes", response_model=list[OrderItemResponse], summary="Получение позиций заказа")
async def get_order_dishes(order_id: PositiveID, db: AsyncSession = Depends(get_db)):
    """
    Получение позиций заказа
    """
    try: 
        return await OrderItemController.by_order(order_id, db)
    except Exception as exc: 
        raise controller_http_error(exc)
