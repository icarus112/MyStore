from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, result

from app.repository import price_history as price_history_repos
from app.schemas.price_history import PriceHistoryResponse
from app.schemas.product import ProductResponse


async def get_price_history_by_id(product_id: int,
                                  limit,
                                  offset,
                                  db: AsyncSession):
    price_histories = await price_history_repos.get_price_history_by_id(product_id, limit, offset, db)

    if not price_histories:
        raise HTTPException(
            status_code=400,
            detail=f"с id '{product_id}' история изменения цен не найдена"
        )

    result = []
    for p_h in price_histories:
        result.append(PriceHistoryResponse.model_validate(p_h))

    return result
