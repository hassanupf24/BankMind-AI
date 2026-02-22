"""
Role-Based Access Control (RBAC)
================================

Implements role and permission-based access control for API endpoints and agents.
"""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from bank_ai_suite.core.config.constants import AgentType, UserRole


# ─── Permission Matrix ──────────────────────────────────────────────────────

ROLE_PERMISSIONS: dict[UserRole, set[str]] = {
    UserRole.ADMIN: {
        "agents:read", "agents:write", "agents:execute", "agents:manage",
        "reports:read", "reports:write", "reports:export",
        "users:read", "users:write", "users:manage",
        "data:read", "data:write", "data:delete",
        "models:train", "models:deploy", "models:evaluate",
        "audit:read", "config:manage",
    },
    UserRole.MANAGER: {
        "agents:read", "agents:execute",
        "reports:read", "reports:write", "reports:export",
        "users:read",
        "data:read", "data:write",
        "models:evaluate",
        "audit:read",
    },
    UserRole.ANALYST: {
        "agents:read", "agents:execute",
        "reports:read", "reports:write", "reports:export",
        "data:read",
        "models:train", "models:evaluate",
    },
    UserRole.AUDITOR: {
        "agents:read",
        "reports:read", "reports:export",
        "data:read",
        "audit:read",
    },
    UserRole.VIEWER: {
        "agents:read",
        "reports:read",
        "data:read",
    },
    UserRole.API_SERVICE: {
        "agents:read", "agents:execute",
        "data:read", "data:write",
    },
}

# ─── Agent Access Control ────────────────────────────────────────────────────

AGENT_ACCESS: dict[AgentType, set[UserRole]] = {
    AgentType.RISK: {UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST},
    AgentType.FRAUD: {UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST},
    AgentType.REPORTING: {UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST, UserRole.AUDITOR},
    AgentType.STRATEGY: {UserRole.ADMIN, UserRole.MANAGER},
    AgentType.OPERATIONS: {UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST},
    AgentType.MARKET: {UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST},
}


class RBACManager:
    """
    Role-Based Access Control Manager.
    
    Provides methods to check permissions and agent access for authenticated users.
    """
    
    def has_permission(self, role: UserRole, permission: str) -> bool:
        """Check if a role has a specific permission."""
        return permission in ROLE_PERMISSIONS.get(role, set())
    
    def has_agent_access(self, role: UserRole, agent_type: AgentType) -> bool:
        """Check if a role can access a specific agent."""
        return role in AGENT_ACCESS.get(agent_type, set())
    
    def get_permissions(self, role: UserRole) -> set[str]:
        """Get all permissions for a role."""
        return ROLE_PERMISSIONS.get(role, set()).copy()
    
    def check_permission(self, role: UserRole, permission: str) -> None:
        """
        Check permission and raise if unauthorized.
        
        Raises:
            PermissionError: If the role lacks the required permission.
        """
        if not self.has_permission(role, permission):
            raise PermissionError(
                f"Role '{role.value}' does not have permission '{permission}'"
            )
    
    def check_agent_access(self, role: UserRole, agent_type: AgentType) -> None:
        """
        Check agent access and raise if unauthorized.
        
        Raises:
            PermissionError: If the role cannot access the agent.
        """
        if not self.has_agent_access(role, agent_type):
            raise PermissionError(
                f"Role '{role.value}' cannot access agent '{agent_type.value}'"
            )


def require_role(*allowed_roles: UserRole) -> Callable:
    """
    Decorator factory for role-based endpoint protection.
    
    Usage:
        @require_role(UserRole.ADMIN, UserRole.MANAGER)
        async def protected_endpoint(user: UserIdentity, ...):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Extract user from kwargs (FastAPI dependency injection)
            user = kwargs.get("current_user")
            if user is None:
                raise PermissionError("Authentication required")
            
            if user.role not in allowed_roles:
                raise PermissionError(
                    f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
