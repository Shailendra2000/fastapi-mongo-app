from abc import ABC, abstractmethod
from typing import List, Optional
from app.models.product import ProductCreate, ProductUpdate, ProductInDB
from app.core.database import Database
from bson import ObjectId
from datetime import datetime

class ProductRepositoryAbstract(ABC):
    @abstractmethod
    async def create(self, product: ProductCreate) -> ProductInDB:
        pass

    @abstractmethod
    async def find_by_id(self, product_id: str) -> Optional[dict]:
        pass

    @abstractmethod
    async def find_all(self) -> List[dict]:
        pass

    @abstractmethod
    async def update(self, product_id: str, update_data: ProductUpdate) -> Optional[ProductInDB]:
        pass

    @abstractmethod
    async def delete(self, product_id: str) -> Optional[ProductInDB]:
        pass

class ProductRepository(ProductRepositoryAbstract):
    def __init__(self):
        self.collection = Database.get_database()["products"]

    async def create(self, product: ProductCreate) -> ProductInDB:
        product_dict = {
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "category": ObjectId(product.category),
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow()
        }
        
        result = await self.collection.insert_one(product_dict)
        product_dict["_id"] = result.inserted_id
        return ProductInDB(**product_dict)

    async def find_by_id(self, product_id: str) -> Optional[dict]:
        pipeline = [
            {"$match": {"_id": ObjectId(product_id)}},
            {"$lookup": {
                "from": "categories",
                "localField": "category",
                "foreignField": "_id",
                "as": "category"
            }},
            {"$unwind": "$category"}
        ]
        
        async for doc in self.collection.aggregate(pipeline):
            return doc
        return None

    async def find_all(self) -> List[dict]:
        pipeline = [
            {"$lookup": {
                "from": "categories",
                "localField": "category",
                "foreignField": "_id",
                "as": "category"
            }},
            {"$unwind": "$category"},
            {"$sort": {"updatedAt": -1}}
        ]
        
        products = []
        async for doc in self.collection.aggregate(pipeline):
            products.append(doc)
        return products

    async def update(self, product_id: str, update_data: ProductUpdate) -> Optional[ProductInDB]:
        update_dict = {k: v for k, v in update_data.dict(exclude_unset=True).items() if v is not None}
        
        if "category" in update_dict:
            update_dict["category"] = ObjectId(update_dict["category"])
        
        update_dict["updatedAt"] = datetime.utcnow()
        
        result = await self.collection.find_one_and_update(
            {"_id": ObjectId(product_id)},
            {"$set": update_dict},
            return_document=True
        )
        
        return ProductInDB(**result) if result else None

    async def delete(self, product_id: str) -> Optional[ProductInDB]:
        result = await self.collection.find_one_and_delete({"_id": ObjectId(product_id)})
        return ProductInDB(**result) if result else None