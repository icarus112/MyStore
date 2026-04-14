from decimal import Decimal
from datetime import datetime as dt, datetime
from zoneinfo import ZoneInfo

from pydantic import BaseModel, field_validator, ConfigDict, Field, field_serializer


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

class LogResponse(BaseModel):
    id : int
    entity_type: str
    action : str
    message: str
    created_at : datetime

    model_config = ConfigDict(from_attributes=True)

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        local_dt = value.astimezone(ZoneInfo("Europe/Moscow"))
        return local_dt.strftime("%d.%m.%Y %H:%M")

class LogCreate(BaseModel):
    entity_type: str = Field(..., max_length=100)
    action: str = Field(..., max_length=100)
    message: str

    @field_validator("entity_type")
    def entity_type_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("entity_type can't be empty")

        return v

    @field_validator("action")
    def action_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("action can't be empty")

        return v

    @field_validator("message")
    def message_not_empty(cls, v: str) -> str:
        v = v.strip()

        if not v:
            raise ValueError("message can't be empty")

        return v