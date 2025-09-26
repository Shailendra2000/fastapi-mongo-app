from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
from app.core.config import settings
from app.core.database import Database
from app.core.redis_cache import RedisCache
from app.api.routes import auth, product, category
from app.core.middleware import setup_middleware
from app.core.exceptions import setup_exception_handlers
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up...")
    await Database.connect()
    await RedisCache.connect()
    yield
    
    logger.info("Shutting down...")
    await Database.disconnect()
    await RedisCache.disconnect()

app = FastAPI(
    title="Task API",
    description="No desciption",
    version="1.0.0",
    lifespan=lifespan
)

setup_middleware(app)
setup_exception_handlers(app)

@app.get("/health")
async def health_check():
    return {"message": "Welcome to Task Api!"}

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(product.router, prefix="/product", tags=["products"])
app.include_router(category.router, prefix="/category", tags=["categories"])

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=int(settings.PORT),
        reload=True
    )