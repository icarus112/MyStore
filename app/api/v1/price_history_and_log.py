from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependency import get_db
from app.schemas.price_history_and_log import PriceHistoryResponse, LogResponse
from app.service import price_history_and_log as price_history_and_logs_service
router = APIRouter()

@router.get("/price_history", response_model=List[PriceHistoryResponse])
async def get_price_history_by_id(product_id: int,
                                  limit: int = 10,
                                  offset: int = 0,
                                  db: AsyncSession = Depends(get_db)
                                  ):
    return await price_history_and_logs_service.get_price_history_by_id(product_id, limit, offset, db)

@router.get("/log/get/all_logs", response_model=List[LogResponse])
async def get_all_logs(
        limit: int = 10,
        offset: int = 0,
        db: AsyncSession = Depends(get_db)):
    return await price_history_and_logs_service.get_all_logs(limit, offset, db)
