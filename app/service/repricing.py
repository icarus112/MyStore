from decimal import Decimal, ROUND_HALF_UP
from idlelib import history

from sqlalchemy.ext.asyncio import AsyncSession

from app.enum import LogEntityType, LogAction
from app.repository import (product as product_repos, competitor_price as competitor_price_repo
                            , price_history_and_log as price_history_and_log_repos)
from app.schemas.price_history_and_log import LogCreate


async def run_repricing(db: AsyncSession):
    log = LogCreate(
        entity_type=LogEntityType.REPRICING,
        action=LogAction.STARTED,
        message="repricing started"
    )
    await price_history_and_log_repos.create_log(log, db)
    await db.commit()

    products = await product_repos.get_all_products_repricing(db)
    # competitors = await competitor_price_repo.get_all_comp_prices_repricing(db)
    changed_count = 0  # кол-во изменений

    for product in products:
        if product.stock == 0:
            continue
        comp = await competitor_price_repo.get_by_product_id(product.id, db)

        if not comp:
            continue
        old_price = product.current_price
        # 1. изменение цены в случае если product.current_price > comp_price
        comp_price = comp.competitor_price
        if product.current_price > comp_price:
            if comp_price < Decimal("1000"):
                possible_price = (comp_price * Decimal("0.965")).quantize(
                Decimal("0.01"),  # округление до 2 чисел после запятой
                rounding=ROUND_HALF_UP)
            elif comp_price < Decimal("5000"):
                possible_price = (comp_price * Decimal("0.98")).quantize(
                Decimal("0.01"),  # округление до 2 чисел после запятой
                rounding=ROUND_HALF_UP)
            else:
                possible_price = (comp_price * Decimal("0.99")).quantize(
                Decimal("0.01"),  #округление до 2 чисел после запятой
                rounding=ROUND_HALF_UP)
            product.current_price = max(possible_price, product.min_price)
        # 2. изменение цены если товара стало меньше
        elif product.stock <= 5:
            increased_price = (old_price * Decimal("1.03")).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            if increased_price < comp_price:
                product.current_price = increased_price

        if old_price != product.current_price:
            changed_count += 1
            reason = f"repricing by competitor_price={comp_price}, stock={product.stock}"
            await price_history_and_log_repos.record_price_changes(product.id,
                                                                   old_price,
                                                                   product.current_price,
                                                                   reason=reason,
                                                                   db=db)

            message = (
                f"product_id= {product.id} updated from repricing "
                f"current price: {old_price} -> {product.current_price}"
            )
            log = LogCreate(
                entity_type=LogEntityType.REPRICING,
                action=LogAction.COMPLETED,
                message=message,
            )

            await price_history_and_log_repos.create_log(log, db)

    await db.commit()
    return {
        "status": "success",
        "кол-во изменений": changed_count
    }



