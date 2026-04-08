from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.schemas.product_schemas import ProductCreate, ProductPatch
from database.models import Product

async def get_product_by_id(product_id: int,
                            db: AsyncSession) -> Product | None:
    stmt = (select(Product)
            .where(Product.id == product_id))
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()
    return product

async def get_product_by_sku(sku: str,
                             db: AsyncSession) -> Product | None:
    stmt = (select(Product)
            .where(Product.sku == sku))
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()
    return product

async def create_product(product_set: ProductCreate,
                        db: AsyncSession
                         ) -> Product:
    product = Product(**product_set.model_dump())

    db.add(product)
    await db.flush()
    return product

async def get_product_by_name(name: str,
                            db: AsyncSession) -> Product | None:
    stmt = (select(Product)
            .where(Product.name == name))
    result = await db.execute(stmt)
    product = result.scalar_one_or_none()
    return product