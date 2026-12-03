from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.utils.security import decode_token

security_scheme = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
                    db: Session = Depends(get_db)) -> User:
    """Получить текущего пользователя из токена."""
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    token = credentials.credentials
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token",
    )
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type"
        )
    user_id = int(payload["sub"])
    print(f"DEBUG: SERVER SEARCH USER ID: {user_id}")
    user_stmt = select(User).where(User.id == user_id)
    user = db.execute(user_stmt).scalars().first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user

def require_role(role_name: str):
    """Проверка роли пользователя."""
    def role_checker(user: User = Depends(get_current_user)) -> User:
        if user.role.name != role_name:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail=f"Role'{role_name}' required")
        return user
    return role_checker
    