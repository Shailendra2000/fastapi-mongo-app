from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class Database:
    client = None
    database = None

    @classmethod
    async def connect(cls):
        try:
            cls.client = AsyncIOMotorClient(
                settings.MONGO_URI,
                maxPoolSize=50,
                minPoolSize=5
            )
            cls.database = cls.client.get_default_database()

            await cls.client.admin.command('ping')
            logger.info("Connected to database...")
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            raise e

    @classmethod
    async def disconnect(cls):
        if cls.client:
            cls.client.close()
            logger.info("Database connection closed")

    @classmethod
    def get_database(cls):
        return cls.database