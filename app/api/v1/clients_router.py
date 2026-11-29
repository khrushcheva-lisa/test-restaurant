from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.schemas.clients_schema import ClientCreate, ClientUpdate, ClientResponse
from app.schemas.orders_schema import OrderResponse
from app.api.v1.auth_router import get_current_user, waiter_or_manager, manager_or_admin
from app.core.validation import PositiveID
from app.controllers.clients_controller import ClientController
from app.api.v1.errors import controller_http_error

router=APIRouter(prefix="/clients",tags=["Clients"])

@router.get("/",response_model=list[ClientResponse], summary="Получение списка клиентов")
async def get_clients(session:AsyncSession=Depends(get_db),_=Depends(get_current_user)):
    """
    Получение списка клиентов
    :param session: SQLAlchemy сессия
    :return: Список объектов клиентов
    """
    try: 
        return await ClientController.get_clients(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{client_id}/orders",response_model=list[OrderResponse], summary="Получение списка заказов клиента")
async def get_client_all_orders(client_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(get_current_user)):
    """
    Получение списка заказов клиента
    :param client_id: ID клиента
    :param session: SQLAlchemy сессия
    :return: Список объектов заказов
    """
    try: 
        return await ClientController.get_client_orders(client_id,session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{client_id}",response_model=ClientResponse, summary="Получение информации о клиенте")
async def get_client_by_id(client_id:PositiveID,session:AsyncSession=Depends(get_db),_=Depends(get_current_user)):
    
    """
    Получение информации о клиенте
    :param client_id: ID клиента
    :param session: SQLAlchemy сессия
    :return: Объект клиента
    """
    try: 
        return await ClientController.get_client_by_id(client_id,session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/",response_model=ClientResponse,status_code=status.HTTP_201_CREATED, summary="Создание нового клиента")
async def create_client(data:ClientCreate,session:AsyncSession=Depends(get_db),_=Depends(waiter_or_manager)):
    """
    Создание нового клиента
    :param data: Данные для создания клиента
    :param session: SQLAlchemy сессия
    :return: Объект созданного клиента
    """
    try: 
        return await ClientController.create_client(data,session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{client_id}",response_model=ClientResponse, summary="Обновление информации о клиенте")
async def update_client(client_id:PositiveID,data:ClientUpdate,session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Обновление информации о клиенте
    :param client_id: ID клиента
    :param data: Данные для обновления клиента
    :param session: SQLAlchemy сессия
    :return: Объект обновленного клиента
    """
    try: 
        return await ClientController.update_client(client_id,data,session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{client_id}",status_code=status.HTTP_204_NO_CONTENT, summary="Удаление клиента")
async def delete_client(client_id:PositiveID, session:AsyncSession=Depends(get_db),_=Depends(manager_or_admin)):
    """
    Удаление клиента
    :param client_id: ID клиента
    :param session: SQLAlchemy сессия
    :return: None
    """
    try: 
        await ClientController.delete_client(client_id,session) 
        return None
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/phone/{phone}", response_model=ClientResponse)
async def get_client_by_phone(phone: str, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о клиенте по номеру телефона
    :param phone: Номер телефона клиента
    :param session: SQLAlchemy сессия
    :return: Объект клиента
    """
    return await ClientController.get_by_phone(session, phone)


@router.get("/email", response_model=ClientResponse)
async def get_client_by_email(email: str, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о клиенте по email
    :param email: Email клиента
    :param session: SQLAlchemy сессия
    :return: Объект клиента
    """
    return await ClientController.get_by_email(session, email)
