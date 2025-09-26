from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from enum import Enum
from app.core.config import settings
from typing import Optional
import logging

logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class TokenType(str, Enum):
    ACCESS = "ACCESS"
    REFRESH = "REFRESH"


class SecurityService:
    def __init__(self):
        self.secret_key = settings.JWT_SECRET
        self.algorithm = "HS256"

    def hash_password(self, password: str) -> str:
        truncated = password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
        return pwd_context.hash(truncated)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        truncated = plain_password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
        return pwd_context.verify(truncated, hashed_password)

    def create_token(self, data: dict, token_type: TokenType) -> str:
        to_encode = data.copy()
        expires_delta = timedelta(minutes=15) if token_type == TokenType.ACCESS else timedelta(days=7)
        expire = datetime.utcnow() + expires_delta

        to_encode.update({
            "exp": expire,
            "tokenType": token_type.value
        })

        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str) -> Optional[dict]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            logger.warning("Invalid JWT token")
            return None


security_service = SecurityService()
