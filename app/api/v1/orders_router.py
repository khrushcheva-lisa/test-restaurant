from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.errors import controller_http_error
from app.api.v1.auth_router import manager_or_admin, waiter_or_manager
from app.schemas.orders_schema import OrderCreate, OrderUpdate, OrderResponse
from app.controllers.orders_controller import OrderController
from app.controllers.order_items_controller import OrderItemController
from app.schemas.order_items_schema import OrderItemResponse

router = APIRouter(prefix="/orders", tags=["Orders"])

@router.get("/", response_model=list[OrderResponse], summary="Получение списка всех заказов")
async def get_orders(session: AsyncSession = Depends(get_db)):
    """
    Получение списка всех заказов
    param session: SQLAlchemy сессия
    return: Список объектов заказов
    """
    try: 
        return await OrderController.get_all(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/client/{client_id}", response_model=list[OrderResponse], summary="Получение заказов клиента")
async def get_client_orders(client_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение заказов клиента
    param client_id: ID клиента
    param session: SQLAlchemy сессия
    return: Список объектов заказов
    """
    try: 
        return await OrderController.by_client(client_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/waiter/{waiter_id}", response_model=list[OrderResponse], summary="Получение заказов официанта")
async def get_waiter_orders(waiter_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение заказов официанта
    param waiter_id: ID официанта
    param session: SQLAlchemy сессия
    return: Список объектов заказов
    """
    try: 
        return await OrderController.by_waiter(waiter_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/table/{table_id}", response_model=list[OrderResponse], summary="Получение заказов по столу")
async def get_table_orders(table_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение заказов по столу
    param table_id: ID стола
    param session: SQLAlchemy сессия
    return: Список объектов заказов
    """
    try: 
        return await OrderController.by_table(table_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{order_id}", response_model=OrderResponse, summary="Получение информации о заказе")
async def get_order_by_id(order_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о заказе
    param order_id: ID заказа
    param session: SQLAlchemy сессия   
    return: Объект заказа
    """
    try: 
        return await OrderController.get_by_id(order_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового заказа")
async def create_order(data: OrderCreate, session: AsyncSession = Depends(get_db), _=Depends(waiter_or_manager)):
    """
    Создание нового заказа
    param data: Данные для создания заказа
    param session: SQLAlchemy сессия
    return: Объект созданного заказа
    """
    try: 
        return await OrderController.create(data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{order_id}", response_model=OrderResponse, summary="Обновление информации о заказе")
async def update_order(order_id: PositiveID, data: OrderUpdate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о заказе
    param order_id: ID заказа
    param data: Данные для обновления заказа
    param session: SQLAlchemy сессия
    return: Объект обновленного заказа
    """
    try: 
        return await OrderController.update(order_id, data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление заказа")
async def delete_order(order_id: PositiveID, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление заказа
    param order_id: ID заказа
    param session: SQLAlchemy сессия
    return: None
    """
    try: 
        await OrderController.delete(order_id, session)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)


@router.get("/{order_id}/dishes", response_model=list[OrderItemResponse], summary="Получение позиций заказа")
async def get_order_dishes(order_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение позиций заказа
    param order_id: ID заказа
    param session: SQLAlchemy сессия
    return: Список объектов позиций заказа
    """
    try: 
        return await OrderItemController.by_order(order_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)
