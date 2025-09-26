from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.user import PyObjectId
from app.models.category import CategoryResponse


class ProductBase(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None
    price: float = Field(..., ge=0)


class ProductCreate(ProductBase):
    category: str = Field(..., description="Category ID")


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(None, ge=0)
    category: Optional[str] = None


class ProductInDB(ProductBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    category: PyObjectId
    createdAt: datetime
    updatedAt: datetime

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
    }


class ProductResponse(ProductBase):
    id: str
    category: CategoryResponse
    createdAt: datetime
    updatedAt: datetime

    model_config = {
        "from_attributes": True,
    }
