from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.category import CategoryCreate, CategoryInDB
from app.core.database import Database
from bson import ObjectId
from datetime import datetime

class CategoryRepositoryAbstract(ABC):
    @abstractmethod
    async def create(self, category: CategoryCreate) -> CategoryInDB:
        pass

    @abstractmethod
    async def find_by_id(self, category_id: str) -> Optional[CategoryInDB]:
        pass

    @abstractmethod
    async def find_all(self) -> List[CategoryInDB]:
        pass

class CategoryRepository(CategoryRepositoryAbstract):
    def __init__(self):
        self.collection = Database.get_database()["categories"]

    async def create(self, category: CategoryCreate) -> CategoryInDB:
        category_dict = {
            "name": category.name,
            "description": category.description,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        }
        
        result = await self.collection.insert_one(category_dict)
        category_dict["_id"] = result.inserted_id
        return CategoryInDB(**category_dict)

    async def find_by_id(self, category_id: str) -> Optional[CategoryInDB]:
        category_doc = await self.collection.find_one({"_id": ObjectId(category_id)})
        return CategoryInDB(**category_doc) if category_doc else None

    async def find_all(self) -> List[CategoryInDB]:
        cursor = self.collection.find({}).sort("updatedAt", -1)
        categories = []
        async for category_doc in cursor:
            categories.append(CategoryInDB(**category_doc))
        return categories