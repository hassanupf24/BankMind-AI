"""
Tests for Security Module
"""

import pytest
from bank_ai_suite.core.security.auth import (
    AuthManager, create_access_token, verify_token, UserIdentity,
)
from bank_ai_suite.core.security.rbac import RBACManager, ROLE_PERMISSIONS, AGENT_ACCESS
from bank_ai_suite.core.security.encryption import EncryptionManager
from bank_ai_suite.core.security.audit import AuditLogger, AuditEntry
from bank_ai_suite.core.config.constants import UserRole, AgentType


class TestAuthentication:
    """Test JWT authentication."""
    
    def test_create_and_verify_token(self):
        token = create_access_token(
            user_id="test_user",
            role=UserRole.ANALYST,
        )
        assert isinstance(token, str)
        assert len(token) > 0
        
        identity = verify_token(token)
        assert identity.user_id == "test_user"
        assert identity.role == UserRole.ANALYST
    
    def test_token_with_permissions(self):
        token = create_access_token(
            user_id="admin_user",
            role=UserRole.ADMIN,
            permissions=["agents:execute", "reports:export"],
        )
        
        identity = verify_token(token)
        assert "agents:execute" in identity.permissions
        assert "reports:export" in identity.permissions
    
    def test_auth_manager_register(self):
        manager = AuthManager()
        user_id = manager.register_user(
            username="testuser",
            password_hash="hashed_pwd_123",
            role=UserRole.ANALYST,
        )
        assert user_id is not None
        assert len(user_id) > 0
    
    def test_auth_manager_authenticate(self):
        manager = AuthManager()
        manager.register_user(
            username="testuser",
            password_hash="hashed_pwd_123",
            role=UserRole.ANALYST,
        )
        
        token = manager.authenticate("testuser", "hashed_pwd_123")
        assert token is not None
        
        identity = verify_token(token)
        assert identity.role == UserRole.ANALYST
    
    def test_auth_manager_invalid_credentials(self):
        manager = AuthManager()
        manager.register_user(
            username="testuser",
            password_hash="correct_hash",
            role=UserRole.VIEWER,
        )
        
        result = manager.authenticate("testuser", "wrong_hash")
        assert result is None
    
    def test_auth_manager_revoke(self):
        manager = AuthManager()
        manager.register_user(
            username="testuser",
            password_hash="hash123",
            role=UserRole.ANALYST,
        )
        
        assert manager.revoke_user("testuser") is True
        assert manager.authenticate("testuser", "hash123") is None


class TestRBAC:
    """Test Role-Based Access Control."""
    
    def test_admin_has_all_permissions(self):
        rbac = RBACManager()
        perms = rbac.get_permissions(UserRole.ADMIN)
        assert "agents:read" in perms
        assert "agents:write" in perms
        assert "agents:manage" in perms
        assert "config:manage" in perms
    
    def test_viewer_limited_permissions(self):
        rbac = RBACManager()
        assert rbac.has_permission(UserRole.VIEWER, "agents:read") is True
        assert rbac.has_permission(UserRole.VIEWER, "agents:write") is False
        assert rbac.has_permission(UserRole.VIEWER, "models:train") is False
    
    def test_agent_access_control(self):
        rbac = RBACManager()
        assert rbac.has_agent_access(UserRole.ADMIN, AgentType.RISK) is True
        assert rbac.has_agent_access(UserRole.ADMIN, AgentType.STRATEGY) is True
        assert rbac.has_agent_access(UserRole.VIEWER, AgentType.RISK) is False
    
    def test_check_permission_raises(self):
        rbac = RBACManager()
        with pytest.raises(PermissionError):
            rbac.check_permission(UserRole.VIEWER, "agents:write")
    
    def test_check_agent_access_raises(self):
        rbac = RBACManager()
        with pytest.raises(PermissionError):
            rbac.check_agent_access(UserRole.VIEWER, AgentType.STRATEGY)
    
    def test_auditor_can_access_reporting(self):
        rbac = RBACManager()
        assert rbac.has_agent_access(UserRole.AUDITOR, AgentType.REPORTING) is True
        assert rbac.has_permission(UserRole.AUDITOR, "audit:read") is True


class TestEncryption:
    """Test encryption functionality."""
    
    def test_encrypt_decrypt(self):
        enc = EncryptionManager()
        plaintext = "Sensitive banking data: Account 123456789"
        
        encrypted = enc.encrypt(plaintext)
        assert encrypted != plaintext
        
        decrypted = enc.decrypt(encrypted)
        assert decrypted == plaintext
    
    def test_encrypt_bytes(self):
        enc = EncryptionManager()
        data = b"Binary financial report data"
        
        encrypted = enc.encrypt_bytes(data)
        assert encrypted != data
        
        decrypted = enc.decrypt_bytes(encrypted)
        assert decrypted == data
    
    def test_generate_key(self):
        key = EncryptionManager.generate_key()
        assert isinstance(key, str)
        assert len(key) > 0
    
    def test_hash_password(self):
        hashed, salt = EncryptionManager.hash_password("my_secure_password")
        assert isinstance(hashed, str)
        assert isinstance(salt, str)
        assert len(hashed) > 0
        
        # Same password + same salt = same hash
        hashed2, _ = EncryptionManager.hash_password("my_secure_password", salt)
        assert hashed == hashed2


class TestAuditLogger:
    """Test audit trail logging."""
    
    def test_log_entry(self):
        audit = AuditLogger()
        entry = audit.log(
            action="test_action",
            resource_type="test_resource",
            user_id="test_user",
        )
        
        assert entry.action == "test_action"
        assert entry.user_id == "test_user"
        assert entry.status == "success"
        assert entry.audit_id is not None
    
    def test_log_agent_execution(self):
        audit = AuditLogger()
        entry = audit.log_agent_execution(
            agent_type="risk_intelligence",
            task_id="task-123",
            user_id="analyst_1",
            status="success",
            duration_ms=145.5,
        )
        
        assert entry.action == "agent_execution"
        assert entry.agent_type == "risk_intelligence"
    
    def test_log_data_access(self):
        audit = AuditLogger()
        entry = audit.log_data_access(
            user_id="analyst_1",
            table_name="transactions",
            operation="read",
            row_count=1000,
        )
        
        assert entry.action == "data_read"
        assert entry.resource_id == "transactions"
    
    def test_log_authentication(self):
        audit = AuditLogger()
        entry = audit.log_authentication(
            user_id="admin",
            event_type="login",
            success=True,
            ip_address="192.168.1.1",
        )
        
        assert entry.action == "auth_login"
        assert entry.ip_address == "192.168.1.1"
    
    def test_get_entries_filtered(self):
        audit = AuditLogger()
        audit.log(action="action_a", resource_type="r1", user_id="user1")
        audit.log(action="action_b", resource_type="r2", user_id="user2")
        audit.log(action="action_a", resource_type="r3", user_id="user1")
        
        entries = audit.get_entries(user_id="user1")
        assert len(entries) == 2
        
        entries = audit.get_entries(action="action_b")
        assert len(entries) == 1
    
    def test_export_entries(self):
        audit = AuditLogger()
        audit.log(action="test", resource_type="test")
        
        exported = audit.export_entries()
        assert isinstance(exported, str)
        assert "test" in exported
