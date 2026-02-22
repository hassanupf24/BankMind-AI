"""
Fraud Agent Schemas
===================

Request/Response schemas for the Fraud Detection Agent.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import AgentRequest, AgentResponse


class TransactionRecord(BaseModel):
    """Single transaction record for fraud analysis."""
    transaction_id: str
    account_id: str
    timestamp: str
    amount: float
    currency: str = "USD"
    transaction_type: str  # debit, credit, transfer, withdrawal, payment
    merchant_category: Optional[str] = None
    merchant_name: Optional[str] = None
    location_country: Optional[str] = None
    location_city: Optional[str] = None
    channel: str = "online"  # online, atm, pos, mobile, branch
    ip_address: Optional[str] = None
    device_id: Optional[str] = None


class CustomerProfile(BaseModel):
    """Customer behavioral profile for anomaly detection."""
    customer_id: str
    account_id: str
    avg_transaction_amount: float = 0.0
    avg_daily_transactions: float = 0.0
    typical_countries: list[str] = Field(default_factory=list)
    typical_merchants: list[str] = Field(default_factory=list)
    typical_channels: list[str] = Field(default_factory=list)
    account_age_days: int = 0
    risk_score_history: list[float] = Field(default_factory=list)


class FraudRequest(AgentRequest):
    """Request schema for Fraud Detection Agent."""
    
    analysis_type: str = Field(
        ...,
        description="Type: real_time_scoring, batch_analysis, behavior_modeling, anomaly_detection"
    )
    transactions: list[TransactionRecord] = Field(default_factory=list)
    customer_profile: Optional[CustomerProfile] = None
    detection_threshold: float = Field(default=0.7, ge=0.0, le=1.0)
    include_explanation: bool = True


class FraudAlert(BaseModel):
    """Individual fraud alert."""
    alert_id: str
    transaction_id: str
    account_id: str
    fraud_score: float
    risk_level: str  # low, medium, high, critical
    fraud_type: str  # velocity, amount_anomaly, geo_anomaly, pattern, synthetic
    description: str
    indicators: list[str]
    recommended_action: str
    confidence: float


class BehaviorProfile(BaseModel):
    """Computed behavioral profile."""
    account_id: str
    spending_pattern: str
    velocity_score: float
    amount_anomaly_score: float
    geo_risk_score: float
    channel_risk_score: float
    overall_risk_score: float
    anomalous_features: list[str]


class FraudResponse(AgentResponse):
    """Response schema for Fraud Detection Agent."""
    
    analysis_type: str = ""
    alerts: list[FraudAlert] = Field(default_factory=list)
    behavior_profiles: list[BehaviorProfile] = Field(default_factory=list)
    total_transactions_analyzed: int = 0
    flagged_count: int = 0
    total_flagged_amount: float = 0.0
    detection_summary: dict[str, Any] = Field(default_factory=dict)
