from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependency import get_db
from app.service import repricing as repricing_service

router = APIRouter()

@router.post("/repricing")
async def repricing(db: AsyncSession = Depends(get_db)) -> dict:
    return await repricing_service.run_repricing(db)