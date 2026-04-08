from decimal import Decimal
from typing import List

from pydantic import BaseModel, Field, field_validator, ConfigDict, model_validator
from datetime import datetime as dt

from sqlalchemy.engine import create

from database.models import PriceHistory

#Request- Данные отправляются в БД(POST)
#Response- Данные отправляются c БД клиенту(GETк)

class PriceHistorySchema(BaseModel):
    id: int
    product_id: int
    old_price: Decimal
    new_price: Decimal
    reason: str
    created_at: dt

    @field_validator('old_price')
    def check_old_price_positive(cls, v):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

    @field_validator('new_price')
    def check_new_price_positive(cls, v):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v

    model_config = ConfigDict(from_attributes=True)

# products:
# - id
# - name
# - sku
# - current_price
# - min_price
# - stock
# - is_promoted
class ProductCreate(BaseModel):
    name: str = Field(..., max_length=127)
    sku: str = Field(..., max_length=127)
    current_price: Decimal
    min_price: Decimal
    stock: int
    is_promoted: bool=False

    @model_validator(mode="after")
    def check_prices(self):
        if self.current_price < self.min_price:
            raise ValueError("current_price должен быть >= чем min_price")

        return self

    @field_validator("current_price")
    def current_price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("current_price must be positive")

        return v

    @field_validator("min_price")
    def min_price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("min_price must be positive")

        return v

    @field_validator("stock")
    def stock_must_be_positive(cls, v: Decimal) -> Decimal:
        if v < 0:
            raise ValueError("stock must be positive")

        return v

    @field_validator("name")
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("name can't be empty")

        return v

class ProductResponse(BaseModel):
    id: int
    name: str = Field(..., max_length=127)
    sku: str = Field(..., max_length=127)
    current_price: Decimal
    min_price: Decimal
    stock: int
    is_promoted: bool

    model_config = {"from_attributes": True}


class ProductPatch(BaseModel):
    # model_config = {"from_attributes": True}
    name: str | None = Field(None, max_length=127)
    sku: str | None = Field(None, max_length=127)
    current_price: Decimal| None = None
    min_price: Decimal| None = None
    min_price: Decimal| None = None
    stock: int| None = None
    is_promoted: bool| None = None

    @field_validator("current_price")
    def current_price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("current_price must be positive")

        return v

    @field_validator("min_price")
    def min_price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("min_price must be positive")

        return v

    @field_validator("stock")
    def stock_must_be_positive(cls, v: Decimal) -> Decimal:
        if v < 0:
            raise ValueError("stock must be positive")

        return v

    @field_validator("name")
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("name can't be empty")

        return v



# class PriceHistory(BaseModel):
#     id: int
#     old_price: Decimal
#     new_price: Decimal
#     reason: str
#
#     @field_validator('old_price')
#     def check_price_positive(cls, v):
#         if v <= 0:
#             raise ValueError('Price must be positive')
#         return v
#
#     class Config:
#         from_attributes = True  # Это важно для работы с SQLAlchemy
#         arbitrary_types_allowed = True  # Разрешаем произвольные типы

# Пример использования
# product_data = {
#     "name": "Product Name",
#     "sku": "SKU123",
#     "current_price": Decimal("29.99"),
#     "min_price": Decimal("10.00"),
#     "stock": 100,
#     "is_promoted": True,
#     "price_history": []
# }

# product = ProductRequest(**product_data)
# print(product)