from fastapi import APIRouter, Depends, HTTPException, status
from bson import ObjectId
from app.models.product import ProductCreate, ProductUpdate
from app.services.product_service import ProductService
from app.repositories.product_repository import ProductRepository
from app.repositories.category_repository import CategoryRepository
from app.core.deps import get_current_user

router = APIRouter()

def get_product_service():
    product_repository = ProductRepository()
    return ProductService(product_repository)

@router.get("/", response_model=dict)
async def get_all_products(
    product_service: ProductService = Depends(get_product_service)
):
    products = await product_service.get_all()
    
    product_list = []
    for product in products:
        product_list.append({
            "id": str(product["_id"]),
            "name": product["name"],
            "description": product.get("description"),
            "price": product["price"],
            "category": {
                "id": str(product["category"]["_id"]),
                "name": product["category"]["name"],
                "description": product["category"].get("description"),
                "createdAt": product["category"]["createdAt"],
                "updatedAt": product["category"]["updatedAt"]
            },
            "createdAt": product["createdAt"],
            "updatedAt": product["updatedAt"]
        })
    
    return {"products": product_list}

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    product_service: ProductService = Depends(get_product_service),
    current_user: dict = Depends(get_current_user)
):
    if not ObjectId.is_valid(product_data.category):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category must be a valid ID"
        )
    
    category_repo = CategoryRepository()
    category = await category_repo.find_by_id(product_data.category)
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category does not exist"
        )
    
    product = await product_service.create(product_data)
    
    return {
        "product": {
            "id": str(product.id),
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "category": str(product.category),
            "createdAt": product.createdAt,
            "updatedAt": product.updatedAt
        }
    }

@router.put("/{product_id}", response_model=dict)
async def update_product(
    product_id: str,
    update_data: ProductUpdate,
    product_service: ProductService = Depends(get_product_service),
    current_user: dict = Depends(get_current_user)
):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid product ID"
        )
    
    if update_data.category:
        if not ObjectId.is_valid(update_data.category):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category must be a valid ID"
            )
        
        category_repo = CategoryRepository()
        category = await category_repo.find_by_id(update_data.category)
        if not category:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category does not exist"
            )
    
    updated_product = await product_service.update(product_id, update_data)
    
    if not updated_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return {
        "product": {
            "id": str(updated_product.id),
            "name": updated_product.name,
            "description": updated_product.description,
            "price": updated_product.price,
            "category": str(updated_product.category),
            "createdAt": updated_product.createdAt,
            "updatedAt": updated_product.updatedAt
        }
    }

@router.delete("/{product_id}", response_model=dict)
async def delete_product(
    product_id: str,
    product_service: ProductService = Depends(get_product_service),
    current_user: dict = Depends(get_current_user)
):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid product ID"
        )
    
    deleted = await product_service.delete(product_id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return {"message": "Product deleted successfully"}