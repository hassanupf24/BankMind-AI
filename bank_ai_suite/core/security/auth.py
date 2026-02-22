"""
Authentication Module
=====================

JWT-based authentication with token creation, verification, and user management.
"""

from __future__ import annotations

import uuid
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import jwt, JWTError
from pydantic import BaseModel, Field

from bank_ai_suite.core.config.settings import get_settings
from bank_ai_suite.core.config.constants import UserRole


class TokenPayload(BaseModel):
    """JWT token payload structure."""
    sub: str = Field(..., description="Subject (user ID)")
    role: UserRole = Field(..., description="User role")
    exp: datetime = Field(..., description="Expiration time")
    iat: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    jti: str = Field(default_factory=lambda: str(uuid.uuid4()))
    permissions: list[str] = Field(default_factory=list)


class UserIdentity(BaseModel):
    """Authenticated user identity extracted from token."""
    user_id: str
    role: UserRole
    permissions: list[str] = Field(default_factory=list)
    token_id: str = ""


def create_access_token(
    user_id: str,
    role: UserRole,
    permissions: list[str] | None = None,
    expires_delta: timedelta | None = None,
) -> str:
    """
    Create a JWT access token.
    
    Args:
        user_id: Unique user identifier.
        role: User role for RBAC.
        permissions: Additional granular permissions.
        expires_delta: Custom token expiration duration.
    
    Returns:
        Encoded JWT token string.
    """
    settings = get_settings()
    
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.security.jwt_expiration_minutes)
    
    now = int(time.time())
    exp = now + int(expires_delta.total_seconds())
    
    payload_dict = {
        "sub": user_id,
        "role": role.value,
        "exp": exp,
        "iat": now,
        "jti": str(uuid.uuid4()),
        "permissions": permissions or [],
    }
    
    return jwt.encode(
        payload_dict,
        settings.security.jwt_secret_key,
        algorithm=settings.security.jwt_algorithm,
    )


def verify_token(token: str) -> UserIdentity:
    """
    Verify and decode a JWT token.
    
    Args:
        token: JWT token string.
    
    Returns:
        UserIdentity with decoded claims.
    
    Raises:
        jwt.ExpiredSignatureError: Token has expired.
        jwt.InvalidTokenError: Token is invalid.
    """
    settings = get_settings()
    
    payload = jwt.decode(
        token,
        settings.security.jwt_secret_key,
        algorithms=[settings.security.jwt_algorithm],
    )
    
    return UserIdentity(
        user_id=payload["sub"],
        role=UserRole(payload["role"]),
        permissions=payload.get("permissions", []),
        token_id=payload.get("jti", ""),
    )


class AuthManager:
    """
    Authentication manager handling user authentication workflows.
    
    In production, this would integrate with an identity provider (LDAP/OAuth2).
    This implementation provides a local authentication mechanism.
    """
    
    def __init__(self) -> None:
        self._settings = get_settings()
        # In production: replace with database-backed user store
        self._users: dict[str, dict[str, Any]] = {}
    
    def register_user(
        self,
        username: str,
        password_hash: str,
        role: UserRole = UserRole.VIEWER,
        permissions: list[str] | None = None,
    ) -> str:
        """Register a new user and return their user ID."""
        user_id = str(uuid.uuid4())
        self._users[username] = {
            "user_id": user_id,
            "password_hash": password_hash,
            "role": role,
            "permissions": permissions or [],
            "created_at": datetime.now(timezone.utc).isoformat(),
            "is_active": True,
        }
        return user_id
    
    def authenticate(self, username: str, password_hash: str) -> Optional[str]:
        """
        Authenticate user and return JWT token if valid.
        
        Args:
            username: User's username.
            password_hash: Hashed password for verification.
        
        Returns:
            JWT token string or None if authentication fails.
        """
        user = self._users.get(username)
        if not user or user["password_hash"] != password_hash or not user["is_active"]:
            return None
        
        return create_access_token(
            user_id=user["user_id"],
            role=user["role"],
            permissions=user["permissions"],
        )
    
    def revoke_user(self, username: str) -> bool:
        """Deactivate a user account."""
        if username in self._users:
            self._users[username]["is_active"] = False
            return True
        return False
