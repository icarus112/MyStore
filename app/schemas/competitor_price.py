from decimal import Decimal

from pydantic import BaseModel, Field, model_validator, field_validator


class CompetitorPriceResponse(BaseModel):
    id: int
    product_id: int
    competitor_name: str = Field(..., max_length=127)
    competitor_price: Decimal
    url: str

    model_config = {"from_attributes": True}

class CompetitorPriceCreate(BaseModel):
    product_id: int
    competitor_name: str = Field(..., max_length=127)
    competitor_price: Decimal
    url: str

    model_config = {"from_attributes": True}

    @field_validator("competitor_price")
    def competitor_price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("competitor_price must be positive")

        return v

    @field_validator("competitor_name")
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("name can't be empty")

        return v

    @field_validator("url")
    def url_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("url can't be empty")

        return v

class CompetitorPricePatch(BaseModel):
    product_id: int | None = None
    competitor_name: str | None = Field(None, max_length=127)
    competitor_price: Decimal | None = None
    url: str | None

    @field_validator("competitor_price")
    def competitor_price_must_be_positive(cls, v: Decimal) -> Decimal:
        if v <= 0:
            raise ValueError("competitor_price must be positive")

        return v