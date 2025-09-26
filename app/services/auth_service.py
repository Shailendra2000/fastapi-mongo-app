from typing import Optional, Dict, Any
from app.repositories.user_repository import UserRepositoryAbstract
from app.models.user import UserCreate, UserLogin
from app.core.security import security_service, TokenType

class AuthService:
    def __init__(self, user_repository: UserRepositoryAbstract):
        self.user_repository = user_repository

    async def register(self, user_data: UserCreate):
        return await self.user_repository.create(user_data)

    async def login(self, email: str, password: str) -> Dict[str, Any]:
        user = await self.user_repository.find_by_email(email)
        
        if not user:
            return {"is_authenticated": False}
        
        if not security_service.verify_password(password, user.password):
            return {"is_authenticated": False}
        
        token_data = {
            "id": str(user.id),
            "name": user.name,
            "email": user.email
        }
        
        accessToken = security_service.create_token(token_data, TokenType.ACCESS)
        refreshToken = security_service.create_token(token_data, TokenType.REFRESH)
        
        return {
            "is_authenticated": True,
            "tokens": {
                "accessToken": accessToken,
                "refreshToken": refreshToken
            },
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email
            }
        }

    def refreshToken(self, refreshToken: str) -> Optional[str]:
        payload = security_service.verify_token(refreshToken)
        
        if payload and payload.get("tokenType") == TokenType.REFRESH.value:
            token_data = {
                "id": payload["id"],
                "name": payload["name"],
                "email": payload["email"]
            }
            return security_service.create_token(token_data, TokenType.ACCESS)
        
        return None