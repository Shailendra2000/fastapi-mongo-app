from typing import List
from app.repositories.category_repository import CategoryRepositoryAbstract
from app.models.category import CategoryCreate, CategoryInDB

class CategoryService:
    def __init__(self, category_repository: CategoryRepositoryAbstract):
        self.category_repository = category_repository

    async def get_all(self) -> List[CategoryInDB]:
        return await self.category_repository.find_all()

    async def create(self, category_data: CategoryCreate) -> CategoryInDB:
        return await self.category_repository.create(category_data)