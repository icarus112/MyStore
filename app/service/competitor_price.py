from typing import List
from unittest import result

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.competitor_price import CompetitorPriceCreate, CompetitorPricePatch, CompetitorPriceResponse
from app.repository import competitor_price as competitor_price_repos
from app.repository import product as product_repo

async def create_competitor_price(
        competitor_price: CompetitorPriceCreate, db: AsyncSession):
    check = await competitor_price_repos.check_unique_product_id(competitor_price, db)
    if check:
        raise HTTPException(
            status_code=400,
            detail=f"product with id'{check.product_id}' already exists"
        )

    new_competitor_price = await competitor_price_repos.create_competitor_price(competitor_price, db)

    await db.commit()
    await db.refresh(new_competitor_price)
    return new_competitor_price

async def get_by_id(
        competitor_price_id: int,
        db: AsyncSession):
    check = await competitor_price_repos.get_competitor_price_by_id(competitor_price_id, db)

    if not check:
        raise HTTPException(
            status_code=400,
            detail=f"product with id'{competitor_price_id}' not found"
        )

    return check

async def get_by_product_id(
        product_id: int,
        db: AsyncSession):
    check = await competitor_price_repos.get_by_product_id(product_id, db)

    if not check:
        raise HTTPException(
            status_code=400,
            detail=f"product with id'{product_id}' not found"
        )

    return check

async def patch_competitor_price(
        product_id: int,
        competitor_price_patch: CompetitorPricePatch,
        db: AsyncSession):
    check = await competitor_price_repos.get_by_product_id(product_id, db)

    if not check:
        raise HTTPException(
            status_code=400,
            detail=f"competitor product with id'{product_id}' not found"
        )

    patch = competitor_price_patch.model_dump(exclude_unset=True)

    if "product_id" in patch:
        new_product_id = patch["product_id"]
        existing_comp_price = await competitor_price_repos.get_by_product_id(new_product_id, db)
        # надо узнать вообще есть ли Product с таким id
        check_product_exist = await product_repo.get_product_by_id(new_product_id, db)
        if existing_comp_price and existing_comp_price.product_id == new_product_id:
            raise HTTPException(
                status_code=400,
                detail=f"продукт с product_id -'{new_product_id}' уже существует"
            )
        if not check_product_exist:
            raise HTTPException(
                status_code=404,
                detail=f"продукт с product_id -'{new_product_id}' не существует"
            )



    for field, value in patch.items():
        setattr(check, field, value)

    await db.commit()
    await db.refresh(check)

    return check

async def get_all_comp_price(
        limit: int,
        offset: int,
        db: AsyncSession) -> List[CompetitorPriceResponse]:
    comp_prices = await competitor_price_repos.get_all_comp_prices(
        limit, offset, db)
    if not comp_prices:
        raise HTTPException(
            status_code=404,
            detail="никаких результатов не найдено"
        )

    result = []
    for comp_price in comp_prices:
        result.append(CompetitorPriceResponse.model_validate(comp_price))

    return result

async def delete_product_by_prod_id(
        product_id: int,
        db: AsyncSession) -> dict:
    comp_price = await competitor_price_repos.get_by_product_id(product_id, db)
    if not comp_price:
        raise HTTPException(
            status_code=404,
            detail=f"product with id'{product_id}' not found"
        )

    await db.delete(comp_price)
    await db.commit()

    return {
        "status": "success",
        "competitor_price_id": comp_price.id,
        "related_product_id": comp_price.product_id,
        "competitor_name" : comp_price.competitor_name
    }
