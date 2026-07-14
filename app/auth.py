from functools import wraps
from typing import Optional
from fastapi import Request, HTTPException, status
from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer
from app.config import SECRET_KEY, SESSION_MAX_AGE

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
serializer = URLSafeTimedSerializer(SECRET_KEY)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, hash_: str) -> bool:
    return pwd_context.verify(password, hash_)


def create_session_token(user_id: int, role: str) -> str:
    return serializer.dumps({"uid": user_id, "role": role})


def read_session_token(token: str) -> Optional[dict]:
    try:
        return serializer.loads(token, max_age=SESSION_MAX_AGE)
    except Exception:
        return None


async def get_current_user(request: Request) -> Optional[dict]:
    """Extract user from session cookie; returns None if unauthenticated."""
    token = request.cookies.get("tcm_session")
    if not token:
        return None
    data = read_session_token(token)
    return data


def require_role(*roles: str):
    """Decorator for route handlers that require specific roles."""
    def decorator(func):
        @wraps(func)
        async def wrapper(request: Request, *args, **kwargs):
            user = await get_current_user(request)
            if not user:
                raise HTTPException(status_code=status.HTTP_302_FOUND, headers={"Location": "/admin/login"})
            if roles and user.get("role") not in roles:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
            request.state.user = user
            return await func(request, *args, **kwargs)
        return wrapper
    return decorator
