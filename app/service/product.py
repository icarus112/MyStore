from decimal import Decimal
from typing import List

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository import product as product_repos
from app.repository import price_history_and_log as price_history_and_log_repos
from app.schemas.product import ProductPatch, ProductCreate, ProductResponse
from app.schemas.price_history_and_log import LogCreate, LogResponse
from app.enum import LogAction, LogEntityType

async def create_product(product: ProductCreate, db: AsyncSession):
    check = await product_repos.get_product_by_sku(product.sku, db)
    if check:
        raise HTTPException(
            status_code=400,
            detail=f"product '{product.sku}' already exists"
        )

    new_product = await product_repos.create_product(product, db)
    log = LogCreate(
        entity_type=LogEntityType.PRODUCT,
        action=LogAction.CREATED,
        message=f"created : id-'{new_product.id}', sku-'{new_product.sku}'"
    )

    await price_history_and_log_repos.create_log(log, db)

    await db.commit()
    await db.refresh(new_product)

    return new_product

async def get_product_by_name(name: str, db: AsyncSession):
    product = await product_repos.get_product_by_name(name, db)

    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"product with name - '{name}' not found"
        )
    else:
        return product

async def get_product_by_id(id: int, db: AsyncSession):
    product = await product_repos.get_product_by_id(id, db)

    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"product with id - '{id}' not found"
        )
    else:
        return product

async def get_product_by_sku(sku: str, db: AsyncSession):
    product = await product_repos.get_product_by_sku(sku, db)

    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"product with sku - '{sku}' not found"
        )
    else:
        return product

async def patch_product(product_id: int,
                        product: ProductPatch,
                        db: AsyncSession):
    check_product = await product_repos.get_product_by_id(product_id, db)

    if not check_product:
        raise HTTPException(
            status_code=404,
            detail=f"product with id - '{product_id}' not found"
        )

    old_price = check_product.current_price
    old_values = {
        "name": check_product.name,
        "sku": check_product.sku,
        "current_price": check_product.current_price,
        "min_price": check_product.min_price,
        "stock": check_product.stock,
        "is_promoted": check_product.is_promoted,
    }
    old_min_price = check_product.min_price
    patch = product.model_dump(exclude_unset=True)
    # выводить JSON с только полями которые ввел клиент

    # new_sku = await product_repos.get_product_by_sku(check_product.sku, db)
    if "sku" in patch:
        new_sku = patch["sku"]
        existing_product = await product_repos.get_product_by_sku(new_sku, db)
        if existing_product and existing_product.sku == patch["sku"]:
            raise HTTPException(
                status_code=400,
                detail=f"продукт с sku -'{new_sku}' уже существует"
            )

    for field, value in patch.items():
        setattr(check_product, field, value)
    #     отслеживается изменения, и при их наличии
    #    в patch изменяется check_product

    '''так как валидатор который проверял что бы было current_price > min_price
    не очень удобен для этой логике поэтому явно ввели что бы после изменений 
    min_price должен быть меньше current_price
    '''
    if check_product.current_price < check_product.min_price:
        check_product.current_price = check_product.min_price

    if old_price != check_product.current_price:
        reasons = price_history_and_log_repos.create_reason(patch)
        await price_history_and_log_repos.record_price_changes(product_id,
                                                               old_price,
                                                               check_product.current_price,
                                                               reasons,
                                                               db)

    changes = []
    for field, old_value in old_values.items():
        new_value = getattr(check_product, field)
        if old_value != new_value:
            changes.append(f"{field}: {old_value} -> {new_value}")

    message = (
        f"product_id={product_id} updated"
        if not changes
        else f"product_id={product_id}; " + ", ".join(changes)
    )

    log = LogCreate(
        entity_type=LogEntityType.PRODUCT,
        action=LogAction.UPDATED,
        message=message
    )

    await price_history_and_log_repos.create_log(log, db)

    await db.commit()
    await db.refresh(check_product)

    return check_product

async def get_all_products_by_id(
        limit: int,
        offset: int,
        db: AsyncSession) -> List[ProductResponse]:
    products = await product_repos.get_all_products_by_id(limit, offset, db)
    if not products:
        raise HTTPException(
            status_code=404,
            detail="никаких продуктов не найдено"
        )

    """
    сейчас все products это sql объекты, их надо будет 
    перевести в pydantic"""

    result = []
    for product in products:
        result.append(ProductResponse.model_validate(product))

    return result

async def delete_product(product_id: int, db: AsyncSession) -> dict:
    product = await product_repos.get_product_by_id(product_id, db)
    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"product with id - '{product_id}' not found"
        )

    product_name = product.name

    log = LogCreate(
        entity_type=LogEntityType.PRODUCT,
        action=LogAction.DELETED,
        message=f"product_id={product_id} deleted"
    )

    await price_history_and_log_repos.create_log(log, db)

    await db.delete(product)
    await db.commit()

    return {
        "status": "success",
        "product_id": product_id,
        "product_name": product_name
    }


