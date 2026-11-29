from fastapi import APIRouter, Depends, status
from sqlmodel.ext.asyncio.session import AsyncSession
from app.database.database import get_db
from app.core.validation import PositiveID
from app.api.v1.errors import controller_http_error
from app.api.v1.auth_router import manager_or_admin
from app.schemas.employees_schema import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.controllers.employees_controller import EmployeeController

router = APIRouter(prefix="/employees", tags=["Employees"])

@router.get("/", response_model=list[EmployeeResponse], summary="Получение списка сотрудников")
async def get_employees(session: AsyncSession = Depends(get_db)):
    """
    Получение списка сотрудников
    :param session: SQLAlchemy сессия
    :return: Список объектов сотрудников
    """
    try: 
        return await EmployeeController.get_all(session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/waiters", response_model=list[EmployeeResponse], summary="Получение списка официантов")
async def get_waiters(session: AsyncSession = Depends(get_db)):
    """
    Получение списка официантов
    :param session: SQLAlchemy сессия
    :return: Список объектов официантов
    """
    try: 
        return await EmployeeController.get_by_position("Официант", session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/managers", response_model=list[EmployeeResponse], summary="Получение списка менеджеров")
async def get_managers(session: AsyncSession = Depends(get_db)):
    """
    Получение списка менеджеров
    :param session: SQLAlchemy сессия
    :return: Список объектов менеджеров
    """
    try: 
        return await EmployeeController.get_by_position("Менеджер", session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.get("/{employee_id}", response_model=EmployeeResponse, summary="Получение информации о сотруднике")
async def get_employee_by_id(employee_id: PositiveID, session: AsyncSession = Depends(get_db)):
    """
    Получение информации о сотруднике
    :param employee_id: ID сотрудника
    :param session: SQLAlchemy сессия
    :return: Объект сотрудника
    """
    try: 
        return await EmployeeController.get_by_id(employee_id, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.post("/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED, summary="Создание нового сотрудника")
async def create_employee(data: EmployeeCreate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Создание нового сотрудника
    :param data: Данные для создания сотрудника
    :param session: SQLAlchemy сессия
    :return: Объект созданного сотрудника
    """
    try: 
        return await EmployeeController.create(data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.patch("/{employee_id}", response_model=EmployeeResponse, summary="Обновление информации о сотруднике")
async def update_employee(employee_id: PositiveID, data: EmployeeUpdate, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Обновление информации о сотруднике
    :param employee_id: ID сотрудника
    :param data: Данные для обновления сотрудника
    :param session: SQLAlchemy сессия
    :return: Объект обновленного сотрудника
    """
    try: 
        return await EmployeeController.update(employee_id, data, session)
    except Exception as exc: 
        raise controller_http_error(exc)

@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Удаление сотрудника")
async def delete_employee(employee_id: PositiveID, session: AsyncSession = Depends(get_db), _=Depends(manager_or_admin)):
    """
    Удаление сотрудника
    :param employee_id: ID сотрудника
    :param session: SQLAlchemy сессия
    :return: None
    """
    try: 
        await EmployeeController.delete(employee_id, session)
        return None
    except Exception as exc: 
        raise controller_http_error(exc)


