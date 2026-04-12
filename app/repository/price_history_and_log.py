from decimal import Decimal
from typing import List, Sequence

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession


from app.schemas.price_history_and_log import LogCreate
from database.models import Log
from database.models import PriceHistory
from app.enum import PRICE_CHANGE_ENUM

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
        db: AsyncSession) -> Sequence[PriceHistory]:
    stmt = (select(PriceHistory).
            order_by(PriceHistory.product_id).offset(offset).limit(limit))
    result = await db.execute(select(PriceHistory))
    return result.scalars().all()

# ===========================================


async def create_log(data: LogCreate, db: AsyncSession) -> Log:
    log = Log(
        entity_type=data.entity_type,
        action=data.action,
        message=data.message
    )
    db.add(log)
    return log

async def get_all_logs(
        limit: int,
        offset: int,
        db: AsyncSession) -> Sequence[Log]:
    stmt = (select(Log).order_by(desc(Log.id))
            .limit(limit).offset(offset))
    result = await db.execute(stmt)
    return result.scalars().all()
