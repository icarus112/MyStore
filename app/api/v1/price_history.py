from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependency import get_db
from app.schemas.price_history import PriceHistoryResponse
from app.service import price_history as price_history_service
router = APIRouter()

@router.get("/price_history", response_model=List[PriceHistoryResponse])
async def get_price_history_by_id(product_id: int,
                                  limit: int = 10,
                                  offset: int = 0,
                                  db: AsyncSession = Depends(get_db)
                                  ):
    return await price_history_service.get_price_history_by_id(product_id, limit, offset, db)


