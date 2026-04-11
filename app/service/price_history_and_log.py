from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession, result

from app.repository import price_history_and_log as price_history_and_log_repos
from app.schemas.price_history_and_log import PriceHistoryResponse, LogResponse
from app.schemas.product import ProductResponse


async def get_price_history_by_id(product_id: int,
                                  limit,
                                  offset,
                                  db: AsyncSession):
    price_histories = await price_history_and_log_repos.get_price_history_by_id(product_id, limit, offset, db)

    if not price_histories:
        raise HTTPException(
            status_code=400,
            detail=f"с id '{product_id}' история изменения цен не найдена"
        )

    result = []
    for p_h in price_histories:
        result.append(PriceHistoryResponse.model_validate(p_h))

    return result

async def get_all_logs(
        limit: int,
        offset: int,
        db: AsyncSession):
    logs = await price_history_and_log_repos.get_all_logs(limit, offset, db)
    if not logs:
        raise HTTPException(
            status_code=404,
            detail="никаких логов не найдено"
        )

    result = []
    for log in logs:
        result.append(LogResponse.model_validate(log))

    return result
