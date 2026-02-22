"""
Tests for Configuration Module
"""

import pytest
from bank_ai_suite.core.config.settings import Settings, get_settings
from bank_ai_suite.core.config.constants import (
    AgentType, TaskPriority, TaskStatus, UserRole,
    RiskCategory, ReportType, ModelType, ComplianceStandard,
)


class TestSettings:
    """Test application settings."""
    
    def test_default_settings(self):
        settings = Settings()
        assert settings.app_name == "BankMind AI Suite"
        assert settings.app_version == "1.0.0"
        # environment is set to 'testing' by conftest autouse fixture
        assert settings.environment in ("development", "testing")
        assert settings.debug is True
    
    def test_database_settings(self):
        settings = Settings()
        assert settings.database.postgres_host == "localhost"
        assert settings.database.postgres_port == 5432
        assert settings.database.postgres_db == "bankmind_db"
        assert "postgresql" in settings.database.postgres_url
    
    def test_redis_settings(self):
        settings = Settings()
        assert settings.redis.redis_host == "localhost"
        assert settings.redis.redis_port == 6379
        assert "redis://" in settings.redis.redis_url
    
    def test_security_settings(self):
        settings = Settings()
        assert settings.security.jwt_algorithm == "HS256"
        assert settings.security.jwt_expiration_minutes == 60
        assert len(settings.security.cors_origins_list) >= 1
    
    def test_model_settings(self):
        settings = Settings()
        assert settings.models.enable_drift_monitoring is True
        assert settings.models.drift_threshold == 0.1
    
    def test_agent_settings(self):
        settings = Settings()
        assert settings.agent_timeout_seconds == 300
        assert settings.max_concurrent_agents == 10
        assert settings.agent_retry_count == 3


class TestConstants:
    """Test application constants and enums."""
    
    def test_agent_types(self):
        assert len(AgentType) == 6
        assert AgentType.RISK.value == "risk_intelligence"
        assert AgentType.FRAUD.value == "fraud_detection"
    
    def test_task_priorities(self):
        assert TaskPriority.CRITICAL.value == 1
        assert TaskPriority.BACKGROUND.value == 5
        assert TaskPriority.CRITICAL < TaskPriority.BACKGROUND
    
    def test_task_statuses(self):
        assert TaskStatus.PENDING.value == "pending"
        assert TaskStatus.COMPLETED.value == "completed"
    
    def test_user_roles(self):
        assert UserRole.ADMIN.value == "admin"
        assert len(UserRole) == 6
    
    def test_risk_categories(self):
        assert RiskCategory.CREDIT.value == "credit_risk"
        assert len(RiskCategory) == 5
    
    def test_report_types(self):
        assert ReportType.FINANCIAL_STATEMENT.value == "financial_statement"
        assert len(ReportType) >= 7
    
    def test_compliance_standards(self):
        assert ComplianceStandard.BASEL_III.value == "basel_iii"
