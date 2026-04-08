from decimal import Decimal
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession, result
from sqlalchemy import select

from database.models import PriceHistory
from app.enum.price_history import PRICE_CHANGE_ENUM

def create_reason(patch: dict) -> str:
    reasons = []

    if "current_price" in patch:
        reasons.append(PRICE_CHANGE_ENUM.CHANGE_CUR_PRICE)

    if "min_price" in patch:
        reasons.append(PRICE_CHANGE_ENUM.CHANGE_MIN_PRICE)

    reason="; ".join(reasons)
    return reason

async def record_price_changes(product_id: int,
                               old_price: Decimal,
                               current_price: Decimal,
                               reason: str,
                               db: AsyncSession) -> PriceHistory:
    price_history_data = PriceHistory(
        product_id=product_id,
        old_price=old_price,
        new_price=current_price,
        reason=reason
    )

    db.add(price_history_data)
    await db.flush()
    return price_history_data

async def get_price_history_by_id(
        product_id: int,
        limit: int,
        offset: int,
        db: AsyncSession) -> List[PriceHistory]:
    stmt = (select(PriceHistory).
            order_by(PriceHistory.product_id).offset(offset).limit(limit))
    result = await db.execute(select(PriceHistory))
    return result.scalars().all()

