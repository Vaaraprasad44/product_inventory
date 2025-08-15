from pydantic import BaseModel
from typing import Optional
from decimal import Decimal


class Product(BaseModel):
    id: int
    name: str
    sku: str
    quantity: int
    price: Decimal
    description: Optional[str] = None


class CreateProductCommand(BaseModel):
    name: str
    sku: str
    quantity: int
    price: Decimal
    description: Optional[str] = None


class UpdateProductCommand(BaseModel):
    name: str
    sku: str
    quantity: int
    price: Decimal
    description: Optional[str] = None