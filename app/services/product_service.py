from typing import List, Optional
from app.repositories.product_repository import ProductRepositoryAbstract
from app.models.product import ProductCreate, ProductUpdate, ProductInDB

class ProductService:
    def __init__(self, product_repository: ProductRepositoryAbstract):
        self.product_repository = product_repository

    async def get_all(self) -> List[dict]:
        return await self.product_repository.find_all()

    async def create(self, product_data: ProductCreate) -> ProductInDB:
        return await self.product_repository.create(product_data)

    async def update(self, product_id: str, update_data: ProductUpdate) -> Optional[ProductInDB]:
        return await self.product_repository.update(product_id, update_data)

    async def delete(self, product_id: str) -> Optional[ProductInDB]:
        return await self.product_repository.delete(product_id)