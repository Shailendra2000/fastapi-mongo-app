from fastapi import APIRouter, Depends, status
from app.models.category import CategoryCreate
from app.services.category_service import CategoryService
from app.repositories.category_repository import CategoryRepository
from app.core.deps import get_current_user

router = APIRouter()

def get_category_service():
    category_repository = CategoryRepository()
    return CategoryService(category_repository)

@router.get("/", response_model=dict)
async def get_all_categories(
    category_service: CategoryService = Depends(get_category_service),
    current_user: dict = Depends(get_current_user)
):
    categories = await category_service.get_all()
    
    category_list = []
    for category in categories:
        category_list.append({
            "id": str(category.id),
            "name": category.name,
            "description": category.description,
            "createdAt": category.createdAt,
            "updatedAt": category.updatedAt
        })
    
    return {"categories": category_list}

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    category_service: CategoryService = Depends(get_category_service),
    current_user: dict = Depends(get_current_user)
):
    category = await category_service.create(category_data)
    
    return {
        "category": {
            "id": str(category.id),
            "name": category.name,
            "description": category.description,
            "createdAt": category.createdAt,
            "updatedAt": category.updatedAt
        }
    }