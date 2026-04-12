from fastapi import FastAPI
from contextlib import asynccontextmanager

#роуты
from app.api.v1.product import router as product_router
from app.api.v1.price_history_and_log import router as price_history_and_log_router
from app.api.v1.competitor_price import router as competitor_price_router
from app.api.v1.repricing import router as repricing_router

from database.models import Base
from database.engines import async_engine  #подключение к БД

# lifespan - жизненный цикл приложения FastAPI
# код ДО yield выполняется при старте приложения
# код ПОСЛЕ yield - при остановке (если нужен)
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with async_engine.begin() as conn:
        # создаем БД если его нету
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)

# tags нужны для Swagger (группировка)
app.include_router(product_router, prefix="/api/v1/product", tags=["product"])
app.include_router(price_history_and_log_router, prefix="/api/v1/history_and_log", tags=["price_history_and_log"])
app.include_router(competitor_price_router, prefix="/api/v1/competitor_price", tags=["competitor_price"])
app.include_router(repricing_router, prefix="/api/v1/repricing", tags=["repricing"])