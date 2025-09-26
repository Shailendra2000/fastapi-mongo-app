from abc import ABC, abstractmethod
from typing import Optional
from app.models.user import UserCreate, UserInDB
from app.core.database import Database
from app.core.security import security_service
from bson import ObjectId
from datetime import datetime

class UserRepositoryAbstract(ABC):
    @abstractmethod
    async def create(self, user: UserCreate) -> UserInDB:
        pass

    @abstractmethod
    async def find_by_id(self, user_id: str) -> Optional[UserInDB]:
        pass

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[UserInDB]:
        pass

class UserRepository(UserRepositoryAbstract):
    def __init__(self):
        self.collection = Database.get_database()["users"]

    async def create(self, user: UserCreate) -> UserInDB:
        user_dict = {
            "name": user.name,
            "email": user.email.lower(),
            "password": security_service.hash_password(user.password),
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        }
        
        result = await self.collection.insert_one(user_dict)
        user_dict["_id"] = result.inserted_id
        return UserInDB(**user_dict)

    async def find_by_id(self, user_id: str) -> Optional[UserInDB]:
        user_doc = await self.collection.find_one({"_id": ObjectId(user_id)})
        return UserInDB(**user_doc) if user_doc else None

    async def find_by_email(self, email: str) -> Optional[UserInDB]:
        user_doc = await self.collection.find_one({"email": email.lower()})
        return UserInDB(**user_doc) if user_doc else None