"""
Market Agent Schemas
====================

Request/Response schemas for the Market & Customer Intelligence Agent.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import AgentRequest, AgentResponse


class CustomerData(BaseModel):
    """Customer data for segmentation."""
    customer_id: str
    age: Optional[int] = None
    income_bracket: Optional[str] = None
    account_balance: float = 0.0
    num_products: int = 0
    tenure_months: int = 0
    transaction_frequency: float = 0.0
    digital_engagement_score: float = 0.0
    satisfaction_score: Optional[float] = None
    region: Optional[str] = None
    segment: Optional[str] = None


class ProductData(BaseModel):
    """Banking product data."""
    product_id: str
    product_name: str
    category: str  # savings, loans, cards, insurance, investment
    revenue: float = 0.0
    cost: float = 0.0
    num_customers: int = 0
    growth_rate: float = 0.0
    churn_rate: float = 0.0


class TimeSeriesPoint(BaseModel):
    """Time series data point."""
    date: str
    value: float
    label: Optional[str] = None


class MarketRequest(AgentRequest):
    """Request for Market & Customer Intelligence Agent."""
    
    analysis_type: str = Field(
        ...,
        description="Type: segmentation, product_profitability, forecasting"
    )
    customer_data: list[CustomerData] = Field(default_factory=list)
    product_data: list[ProductData] = Field(default_factory=list)
    time_series: list[TimeSeriesPoint] = Field(default_factory=list)
    forecast_periods: int = Field(default=12, ge=1)
    num_segments: int = Field(default=4, ge=2, le=10)


class CustomerSegment(BaseModel):
    """Customer segment result."""
    segment_id: int
    segment_name: str
    size: int
    percentage: float
    avg_balance: float
    avg_products: float
    avg_tenure_months: float
    avg_digital_score: float
    avg_satisfaction: float
    total_revenue_contribution: float
    key_characteristics: list[str]
    recommended_products: list[str]


class ProductProfitability(BaseModel):
    """Product profitability analysis."""
    product_id: str
    product_name: str
    category: str
    revenue: float
    cost: float
    profit: float
    margin: float
    roi: float
    customer_lifetime_value: float
    growth_rate: float
    risk_level: str
    recommendation: str


class ForecastResult(BaseModel):
    """Forecasting result."""
    metric_name: str
    forecast_values: list[dict[str, Any]]
    trend: str  # upward, downward, stable, seasonal
    confidence_interval_lower: list[float]
    confidence_interval_upper: list[float]
    accuracy_metrics: dict[str, float]


class MarketResponse(AgentResponse):
    """Response from Market & Customer Intelligence Agent."""
    
    analysis_type: str = ""
    segments: list[CustomerSegment] = Field(default_factory=list)
    product_profitability: list[ProductProfitability] = Field(default_factory=list)
    forecasts: list[ForecastResult] = Field(default_factory=list)
    market_summary: dict[str, Any] = Field(default_factory=dict)
