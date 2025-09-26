import redis.asyncio as redis
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class RedisCache:
    _instance = None
    client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisCache, cls).__new__(cls)
        return cls._instance

    @classmethod
    async def connect(cls):
        try:
            cls.client = redis.Redis(
                host=settings.REDIS_HOST,
                port=int(settings.REDIS_PORT),
                password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                decode_responses=True
            )
            
            await cls.client.ping()
            logger.info("Connected to Redis store")
        except Exception as e:
            logger.error(f"Redis connection error: {e}")
            raise e

    @classmethod
    async def disconnect(cls):
        if cls.client:
            await cls.client.close()
            logger.info("Redis connection closed")

    @classmethod
    def get_client(cls):
        return cls.client