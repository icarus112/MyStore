from typing import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.competitor_price import CompetitorPriceCreate
from database.models import CompetitorPrice


async def check_unique_product_id(
        competitor_price: CompetitorPriceCreate,
        db: AsyncSession):
    stmt = (select(CompetitorPrice)
            .where(CompetitorPrice.product_id == competitor_price.product_id))
    result = await db.execute(stmt)
    competitor_price_data = result.scalar_one_or_none()
    return competitor_price_data

async def create_competitor_price(competitor_set: CompetitorPriceCreate, db: AsyncSession):
    competitor_price = CompetitorPrice(**competitor_set.model_dump())

    db.add(competitor_price)
    await db.flush()
    return competitor_price

async def get_competitor_price_by_id(
        competitor_price_id: int,
        db: AsyncSession) -> CompetitorPrice | None:

    stmt = (select(CompetitorPrice)
            .where(CompetitorPrice.id == competitor_price_id))
    result = await db.execute(stmt)
    competitor_price_data = result.scalar_one_or_none()
    return competitor_price_data

async def get_by_product_id(
        product_id: int,
        db: AsyncSession) -> CompetitorPrice | None:

    stmt = (select(CompetitorPrice)
            .where(CompetitorPrice.product_id == product_id))
    result = await db.execute(stmt)
    competitor_price_data = result.scalar_one_or_none()
    return competitor_price_data

async def get_by_url(
        url: str,
        db: AsyncSession) -> CompetitorPrice | None:
    stmt = (select(CompetitorPrice).where(CompetitorPrice.url == url))
    result = await db.execute(stmt)
    data = result.scalar_one_or_none()
    return data

async def get_all_comp_prices(
        limit: int,
        offset: int,
        db: AsyncSession)-> Sequence[CompetitorPrice] | None:
    stmt = (select(CompetitorPrice).order_by(CompetitorPrice.product_id)
            .limit(limit).offset(offset))
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_all_comp_prices_repricing(db: AsyncSession) -> Sequence[CompetitorPrice] | None:
    stmt = select(CompetitorPrice).order_by(CompetitorPrice.product_id)
    result = await db.execute(stmt)
    return result.scalars().all()