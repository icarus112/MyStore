from fastapi import FastAPI
from contextlib import asynccontextmanager

#роуты
from app.api.v1.product import router as product_router

from database.models import Base
from database.engines import async_engine  #подключение к БД

# lifespan - жизненный цикл приложения FastAPI
# код ДО yield выполняется при старте приложения
# код ПОСЛЕ yield - при остановке (если нужен)
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with async_engine.begin() as conn:
        # создаем БД если его нетус
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)

# tags нужны для Swagger (группировка)
app.include_router(product_router, prefix="/api/v1", tags=["product"])