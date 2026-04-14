from datetime import datetime as dt
from decimal import Decimal

from sqlalchemy import (Text, DateTime, ForeignKey, func, Integer, Boolean, String, Numeric, UniqueConstraint)
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import relationship, DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase, AsyncAttrs):
    pass


'''
sku-уникальный код товара
stock - кол-во товара на складе
is_promoted - продвигается ли товар
'''
class Product(Base):
    __tablename__ = "product"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    sku: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    current_price: Mapped[Decimal] = mapped_column(Numeric(8,2), nullable=False)
    min_price: Mapped[Decimal] = mapped_column(Numeric(8,2), nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False)
    is_promoted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[dt] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    updated_at: Mapped[dt] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    price_history: Mapped[list["PriceHistory"]] = relationship(
        "PriceHistory", back_populates="product",
        cascade="all, delete-orphan"
    )

    #связь: product(one) <-> comp. prices(many)
    competitor_price = relationship(
        "CompetitorPrice", back_populates="product",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (f"<Product: id={self.id}, sku={self.sku} \n"
                f"name={self.name} ,current_price={self.current_price}\n"
                f"min_price={self.min_price}, stock={self.stock},\n"
                f"is_promoted={self.is_promoted}>")

class CompetitorPrice(Base):
    __tablename__ = "competitor_price"

    __table_args__ = (
        UniqueConstraint("product_id", "url", name="uq_product_url"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    competitor_name: Mapped[str] = mapped_column(String(100), nullable=False)
    competitor_price: Mapped[Decimal] = mapped_column(Numeric(8,2), nullable=False)
    url: Mapped[str] = mapped_column(String, nullable=True)

    product = relationship(
        "Product", back_populates="competitor_price"
    )

    def __repr__(self):
        return (f"CompetitorPrice: id={self.id}, product_id={self.product_id},\n"
                f"competitor_name={self.competitor_name}, competitor_price={self.competitor_price}")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    old_price: Mapped[Decimal] = mapped_column(Numeric(8,2), nullable=False)
    new_price: Mapped[Decimal] = mapped_column(Numeric(8,2), nullable=False)
    reason: Mapped[str] = mapped_column(String(100), nullable=False, default="simple_update")
    created_at: Mapped[dt] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    product: Mapped["Product"] = relationship("Product", back_populates="price_history")

    def __repr__(self):
        return (f"PriceHistory: id={self.id}, product_id={self.product_id},\n"
                f"old_price={self.old_price}, new_price={self.new_price},"
                f"reason={self.reason}")

class Log(Base):
    __tablename__ = "log"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[dt] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    def __repr__(self):
        return (f"Log: id={self.id}, action={self.action},\n "
                f"message={self.message}, created_at={self.created_at}")


