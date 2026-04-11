from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.util import await_only

from app.schemas.product import ProductPatch, ProductResponse, ProductCreate
from app.service import product as product_service
from app.dependency import get_db
router = APIRouter()

@router.post("/create_product", response_model=ProductResponse)
async def create_product(product: ProductCreate,
                   db: AsyncSession = Depends(get_db)):
    return await product_service.create_product(product, db)

@router.get("/product/get/by_name", response_model=ProductResponse)
async def get_products_by_name(name: str, db: AsyncSession = Depends(get_db)):
    return await product_service.get_product_by_name(name, db)

@router.get("/product/get/by_id", response_model=ProductResponse)
async def get_products_by_id(id: int, db: AsyncSession = Depends(get_db)):
    return await product_service.get_product_by_id(id, db)

@router.get("/product/get/by_sku", response_model=ProductResponse)
async def get_products_by_sku(sku: str, db: AsyncSession = Depends(get_db)):
    return await product_service.get_product_by_sku(sku, db)

@router.patch("product/{product_id}", response_model=ProductResponse)
async def patch_product(product_id: int,
                         product: ProductPatch,
                   db: AsyncSession = Depends(get_db)):
    return await product_service.patch_product(product_id, product, db)

@router.get("/product/get/all_products_by_id", response_model=List[ProductResponse])
async def get_all_products(
        limit: int = 10,
        offset: int = 0,
        db: AsyncSession = Depends(get_db)):
    return await product_service.get_all_products_by_id(limit, offset, db)

@router.delete("/product/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    return await product_service.delete_product(product_id, db)