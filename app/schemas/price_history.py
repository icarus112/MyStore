from decimal import Decimal
from datetime import datetime as dt
from pydantic import BaseModel, field_validator, ConfigDict

class CreatePriceHistory(BaseModel):
    product_id: int
    old_price: Decimal
    new_price: Decimal
    reason: str

    @field_validator('old_price')
    def check_old_price_positive(cls, v: Decimal):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

    @field_validator('new_price')
    def check_new_price_positive(cls, v: Decimal):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

    model_config = ConfigDict(from_attributes=True)

class PriceHistoryResponse(BaseModel):
    product_id: int
    old_price: Decimal
    new_price: Decimal
    reason: str
    created_at: dt

    @field_validator('old_price')
    def check_old_price_positive(cls, v: Decimal):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

    @field_validator('new_price')
    def check_new_price_positive(cls, v: Decimal):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

    model_config = ConfigDict(from_attributes=True)