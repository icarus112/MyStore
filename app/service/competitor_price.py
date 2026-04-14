from typing import List
from unittest import result

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.enum import LogEntityType, LogAction
from app.schemas.competitor_price import CompetitorPriceCreate, CompetitorPricePatch, CompetitorPriceResponse
from app.repository import competitor_price as competitor_price_repos
from app.repository import price_history_and_log as price_history_and_log_repos
from app.repository import product as product_repo
from app.schemas.price_history_and_log import LogCreate


async def create_competitor_price(
        competitor_price: CompetitorPriceCreate, db: AsyncSession):

    new_competitor_price = await competitor_price_repos.create_competitor_price(competitor_price, db)

    log = LogCreate(
        entity_type=LogEntityType.COMPETITOR_PRICE,
        action=LogAction.CREATED,
        message=f"created: id-'{new_competitor_price.id}'"
    )

    await price_history_and_log_repos.create_log(log, db)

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
        competitor_id: int,
        competitor_price_patch: CompetitorPricePatch,
        db: AsyncSession):
    check = await competitor_price_repos.get_competitor_price_by_id(competitor_id, db)

    if not check:
        raise HTTPException(
            status_code=400,
            detail=f"competitor product with id'{competitor_id}' not found"
        )

    patch = competitor_price_patch.model_dump(exclude_unset=True)

    if "url" in patch:
        new_url = patch["url"]
        existing_url = await competitor_price_repos.get_by_url(new_url, db)
        if existing_url and check.id != existing_url.id:
            raise HTTPException(
                    status_code=400,
                    detail=f"продукт с url -'{existing_url.url}' уже существует"
                )

    if "product_id" in patch:
        new_product_id = patch["product_id"]
        # надо узнать вообще есть ли Product с таким id
        check_product_exist = await product_repo.get_product_by_id(new_product_id, db)

        # if existing_comp_price and existing_comp_price.product_id == new_product_id:
        #     raise HTTPException(
        #         status_code=400,
        #         detail=f"продукт с product_id -'{new_product_id}' уже существует"
        #     )

        if not check_product_exist:
            raise HTTPException(
                status_code=404,
                detail=f"продукт с product_id -'{new_product_id}' не существует"
            )

    old_values = {
        "product_id": check.product_id,
        "competitor_name": check.competitor_name,
        "competitor_price": check.competitor_price,
        "url": check.url
    }

    for field, value in patch.items():
        setattr(check, field, value)


    changes = []
    for field, old_val in old_values.items():
        new_value = getattr(check, field)
        if old_val != new_value:
            changes.append(f"{field}: {old_val} -> {new_value}")

    message = (
        f"competitor_id={competitor_id} updated"
        if not changes
        else f"competitor_id={competitor_id}; " + ", ".join(changes)
    )

    log = LogCreate(
        entity_type=LogEntityType.COMPETITOR_PRICE,
        action=LogAction.UPDATED,
        message=message
    )

    await price_history_and_log_repos.create_log(log, db)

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

async def delete_product_by_id(
        competitor_id: int,
        db: AsyncSession) -> dict:
    comp_price = await competitor_price_repos.get_competitor_price_by_id(competitor_id, db)
    if not comp_price:
        raise HTTPException(
            status_code=404,
            detail=f"product with id'{competitor_id}' not found"
        )

    log = LogCreate(
        entity_type=LogEntityType.COMPETITOR_PRICE,
        action=LogAction.DELETED,
        message=f"competitor product with our competitor_id'{competitor_id}' deleted"
    )

    await price_history_and_log_repos.create_log(log, db)

    await db.delete(comp_price)
    await db.commit()

    return {
        "status": "success",
        "competitor_price_id": comp_price.id,
        "related_product_id": comp_price.product_id,
        "competitor_name" : comp_price.competitor_name
    }
