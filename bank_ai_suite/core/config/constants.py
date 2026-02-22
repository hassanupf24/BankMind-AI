"""
Application Constants
=====================

Centralized constants used across the BankMind AI Suite.
"""

from enum import Enum, auto


# ─── Agent Identifiers ───────────────────────────────────────────────────────

class AgentType(str, Enum):
    """Enumeration of all available AI agents."""
    RISK = "risk_intelligence"
    FRAUD = "fraud_detection"
    REPORTING = "reporting_compliance"
    STRATEGY = "strategy_planning"
    OPERATIONS = "operational_intelligence"
    MARKET = "market_customer_intelligence"


# ─── Task Priorities ─────────────────────────────────────────────────────────

class TaskPriority(int, Enum):
    """Task priority levels for the orchestrator."""
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    BACKGROUND = 5


# ─── Task Status ─────────────────────────────────────────────────────────────

class TaskStatus(str, Enum):
    """Task execution status."""
    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


# ─── User Roles ──────────────────────────────────────────────────────────────

class UserRole(str, Enum):
    """RBAC user roles."""
    ADMIN = "admin"
    ANALYST = "analyst"
    AUDITOR = "auditor"
    MANAGER = "manager"
    VIEWER = "viewer"
    API_SERVICE = "api_service"


# ─── Risk Categories ─────────────────────────────────────────────────────────

class RiskCategory(str, Enum):
    """Basel-aligned risk categories."""
    CREDIT = "credit_risk"
    MARKET = "market_risk"
    OPERATIONAL = "operational_risk"
    LIQUIDITY = "liquidity_risk"
    CONCENTRATION = "concentration_risk"


# ─── Report Types ────────────────────────────────────────────────────────────

class ReportType(str, Enum):
    """Available report types for generation."""
    FINANCIAL_STATEMENT = "financial_statement"
    RISK_ASSESSMENT = "risk_assessment"
    CAPITAL_ADEQUACY = "capital_adequacy"
    FRAUD_SUMMARY = "fraud_summary"
    OPERATIONS_KPI = "operations_kpi"
    STRATEGIC_PLAN = "strategic_plan"
    MARKET_ANALYSIS = "market_analysis"
    EXECUTIVE_SUMMARY = "executive_summary"


# ─── Model Types ─────────────────────────────────────────────────────────────

class ModelType(str, Enum):
    """ML model types used across agents."""
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"
    RANDOM_FOREST = "random_forest"
    LOGISTIC_REGRESSION = "logistic_regression"
    NEURAL_NETWORK = "neural_network"
    ISOLATION_FOREST = "isolation_forest"
    PROPHET = "prophet"
    ARIMA = "arima"


# ─── Compliance Standards ────────────────────────────────────────────────────

class ComplianceStandard(str, Enum):
    """Regulatory compliance standards."""
    BASEL_III = "basel_iii"
    BASEL_IV = "basel_iv"
    IFRS_9 = "ifrs_9"
    AML = "anti_money_laundering"
    KYC = "know_your_customer"


# ─── System Constants ────────────────────────────────────────────────────────

MAX_BATCH_SIZE: int = 10_000
DEFAULT_PAGE_SIZE: int = 100
MAX_PAGE_SIZE: int = 1_000
CACHE_TTL_SECONDS: int = 300
MODEL_ARTIFACT_DIR: str = "model_artifacts"
AUDIT_LOG_TABLE: str = "audit_logs"
METRICS_COLLECTION_INTERVAL: int = 60
