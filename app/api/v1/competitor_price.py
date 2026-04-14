from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependency import get_db
from app.schemas.competitor_price import CompetitorPriceResponse, CompetitorPriceCreate, CompetitorPricePatch
from app.service import competitor_price as competitor_price_service

router = APIRouter()

@router.post("/create_competitor_price", response_model=CompetitorPriceResponse)
async def create_competitor_price(
        competitor_price: CompetitorPriceCreate,
        db: AsyncSession = Depends(get_db)):
    return await competitor_price_service.create_competitor_price(competitor_price, db)


@router.get("/competitor_price/get/by_competitor_id", response_model=CompetitorPriceResponse)
async def get_competitor_price_by_competitor_id(
        competitor_id: int,
        db: AsyncSession = Depends(get_db)):
    return await competitor_price_service.get_by_id(competitor_id, db)

@router.get("/competitor_price/get/by_product_id", response_model=CompetitorPriceResponse)
async def get_competitor_price_by_product_id(
        product_id: int,
        db: AsyncSession = Depends(get_db)):
    return await competitor_price_service.get_by_product_id(product_id, db)

@router.patch("/competitor_price/{competitor_id}", response_model=CompetitorPriceResponse)
async def patch_competitor_price(
        competitor_id: int,
        competitor_price_patch: CompetitorPricePatch,
        db: AsyncSession = Depends(get_db)):
    return await competitor_price_service.patch_competitor_price(competitor_id,competitor_price_patch, db)

@router.get("/competitor_price/get/all", response_model=List[CompetitorPriceResponse])
async def get_all_competitor_price(
        limit: int = 10,
        offset: int = 0,
        db: AsyncSession = Depends(get_db)):
    return await competitor_price_service.get_all_comp_price(limit, offset, db)

@router.delete("/product/{competitor_id}")
async def delete_product_by_prod_id(competitor_id: int, db: AsyncSession = Depends(get_db)):
    return await competitor_price_service.delete_product_by_id(competitor_id, db)