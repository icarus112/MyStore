from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository import product as product_repos
from app.schemas.product_schemas import ProductPatch, ProductCreate, ProductResponse

async def create_product(product: ProductCreate, db: AsyncSession):
    check = await product_repos.get_product_by_sku(product.sku, db)
    if check:
        raise HTTPException(
            status_code=400,
            detail=f"product '{product.sku}' already exists"
        )

    new_product = await product_repos.create_product(product, db)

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
    patch = product.model_dump(exclude_unset=True)

    for field, value in patch.items():
        setattr(check_product, field, value)

    '''так как валидатор который проверял что бы было current_price > min_price
    не очень удобен для этой логике поэтому явно ввели что бы после изменений 
    min_price должен быть меньше current_price
    '''
    if check_product.current_price < check_product.min_price:
        check_product.current_price = check_product.min_price

    await db.commit()
    await db.refresh(check_product)

    return check_product




