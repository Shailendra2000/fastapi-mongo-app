from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.user import PyObjectId


class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1)
    description: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryInDB(CategoryBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    parent_category: Optional[PyObjectId] = None
    createdAt: datetime
    updatedAt: datetime

    model_config = {
        "populate_by_name": True, 
        "arbitrary_types_allowed": True,
    }


class CategoryResponse(CategoryBase):
    id: str
    createdAt: datetime
    updatedAt: datetime

    model_config = {
        "from_attributes": True,
    }
