from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId
from typing import Optional
from datetime import datetime
from pydantic import GetCoreSchemaHandler
from pydantic_core import core_schema


class PyObjectId(ObjectId):

    @classmethod
    def __get_pydantic_core_schema__(cls, source_type, handler: GetCoreSchemaHandler):
        return core_schema.union_schema(
            [
                core_schema.no_info_after_validator_function(
                    cls.validate, core_schema.str_schema()
                ),
                core_schema.no_info_after_validator_function(
                    cls.validate, core_schema.is_instance_schema(ObjectId)
                ),
            ],
            serialization=core_schema.plain_serializer_function_ser_schema(str),
        )

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str) and ObjectId.is_valid(v):
            return ObjectId(v)
        raise ValueError("Invalid ObjectId")


class UserBase(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    refreshToken: str


class UserInDB(UserBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    password: str
    createdAt: datetime
    updatedAt: datetime

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
    }


class UserResponse(UserBase):
    id: str

    model_config = {
        "from_attributes": True,
    }
