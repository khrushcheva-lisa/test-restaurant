import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.validation import translate_validation_error

from app.api.v1.auth_router import router as auth_router_v1
from app.api.v1.dishes_router import router as dishes_router_v1
from app.api.v1.clients_router import router as clients_router_v1
from app.api.v1.dishes_categories_router import router as dishes_categories_router_v1
from app.api.v1.ingredients_router import router as ingredients_router_v1
from app.api.v1.dishes_ingredients_router import router as dishes_ingredients_router_v1
from app.api.v1.employees_router import router as employees_router_v1
from app.api.v1.roles_router import router as roles_router_v1
from app.api.v1.tables_router import router as tables_router_v1
from app.api.v1.waiter_tables_router import router as waiter_tables_router_v1
from app.api.v1.orders_router import router as orders_router_v1
from app.api.v1.order_items_router import router as order_items_router_v1
from app.api.v1.menus_router import router as menus_router_v1
from app.api.v1.users_router import router as users_router_v1
from app.api.v1.waiters_router import router as waiters_router_v1

from app.database.database import initialize_database

logger = logging.getLogger(__name__)


@asynccontextmanager
async def on_startup(app: FastAPI):
    """Подготавливает пустую БД до начала обработки HTTP-запросов."""
    logger.info("Запуск инициализации базы данных...")
    try:
        # Инициализация синхронная (create_all + seed), поэтому выносим её
        # из event loop. Ошибка намеренно прерывает запуск приложения.
        await asyncio.to_thread(initialize_database)
    except Exception:
        logger.exception("Не удалось инициализировать базу данных")
        raise

    logger.info("Инициализация базы данных успешно завершена")
    yield


def register_exception_handlers(application: FastAPI):
    """Регистрация обработчиков ошибок."""

    @application.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError
    ):
        details = []

        for error in exc.errors():
            location = error.get("loc", ())
            field = location[-1] if location else "unknown"

            details.append({
                "field": field,
                "message": translate_validation_error(error)
            })

        return JSONResponse(
            status_code=422,
            content={
                "success": False,
                "error": "Ошибка валидации входных данных",
                "details": details,
                "path": request.url.path
            }
        )

    @application.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request,
        exc: HTTPException
    ):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": exc.detail,
                "path": request.url.path
            },
            headers=exc.headers
        )

    @application.exception_handler(Exception)
    async def unexpected_exception_handler(
        request: Request,
        exc: Exception
    ):
        logger.exception(
            "Непредвиденная ошибка при обработке запроса: %s",
            request.url.path
        )

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "Внутренняя ошибка сервера",
                "path": request.url.path
            }
        )


# Lifespan должен принадлежать ГЛАВНОМУ приложению.
# Lifespan дочерних приложений, подключённых через mount(), отдельно
# автоматически не запускается.
main_app = FastAPI(
    title="Restaurant API",
    lifespan=on_startup
)

app_v1 = FastAPI(
    title="Restaurant REST API v1",
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

register_exception_handlers(app_v1)

app_v1.include_router(auth_router_v1)
app_v1.include_router(dishes_router_v1)
app_v1.include_router(clients_router_v1)
app_v1.include_router(dishes_categories_router_v1)
app_v1.include_router(ingredients_router_v1)
app_v1.include_router(dishes_ingredients_router_v1)
app_v1.include_router(employees_router_v1)
app_v1.include_router(roles_router_v1)
app_v1.include_router(tables_router_v1)
app_v1.include_router(waiter_tables_router_v1)
app_v1.include_router(orders_router_v1)
app_v1.include_router(order_items_router_v1)
app_v1.include_router(menus_router_v1)
app_v1.include_router(users_router_v1)
app_v1.include_router(waiters_router_v1)


app_v2 = FastAPI(
    title="Restaurant API v2",
    version="2.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc"
)

register_exception_handlers(app_v2)

main_app.mount("/api/v1", app_v1)
main_app.mount("/api/v2", app_v2)


@main_app.get("/", tags=["System"])
async def root():
    return {"message": "Restaurant API is working"}
