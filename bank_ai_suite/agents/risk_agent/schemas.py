"""
Risk Agent Schemas
==================

Request/Response schemas for the Risk Intelligence Agent.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import AgentRequest, AgentResponse
from bank_ai_suite.core.config.constants import RiskCategory


class CreditScoreInput(BaseModel):
    """Input data for credit scoring."""
    customer_id: str
    annual_income: float
    debt_to_income_ratio: float
    credit_history_years: float
    num_open_accounts: int
    num_delinquencies: int
    total_credit_limit: float
    current_balance: float
    employment_status: str
    loan_amount: Optional[float] = None


class PortfolioRiskInput(BaseModel):
    """Input for portfolio risk analysis."""
    portfolio_id: str
    asset_values: list[float]
    asset_weights: list[float]
    asset_returns: list[list[float]]  # Historical returns matrix
    confidence_level: float = Field(default=0.95, ge=0.9, le=0.999)
    holding_period_days: int = Field(default=10, ge=1)


class StressTestScenario(BaseModel):
    """Stress test scenario definition."""
    scenario_name: str
    gdp_shock_pct: float = 0.0
    interest_rate_shock_bps: int = 0
    unemployment_shock_pct: float = 0.0
    property_price_shock_pct: float = 0.0
    fx_shock_pct: float = 0.0
    custom_shocks: dict[str, float] = Field(default_factory=dict)


class RiskRequest(AgentRequest):
    """Request schema for Risk Intelligence Agent."""
    
    analysis_type: str = Field(
        ...,
        description="Type: credit_scoring, portfolio_risk, stress_test, monte_carlo"
    )
    risk_category: RiskCategory = RiskCategory.CREDIT
    credit_input: Optional[CreditScoreInput] = None
    portfolio_input: Optional[PortfolioRiskInput] = None
    stress_scenarios: list[StressTestScenario] = Field(default_factory=list)
    num_simulations: int = Field(default=10000, ge=100)


class CreditScoreResult(BaseModel):
    """Credit scoring result."""
    customer_id: str
    credit_score: float
    risk_grade: str  # AAA, AA, A, BBB, BB, B, CCC, CC, C, D
    probability_of_default: float
    expected_loss: float
    risk_factors: dict[str, float]
    recommendation: str


class PortfolioRiskResult(BaseModel):
    """Portfolio risk analysis result."""
    portfolio_id: str
    value_at_risk: float
    conditional_var: float  # Expected Shortfall
    volatility: float
    sharpe_ratio: float
    max_drawdown: float
    risk_decomposition: dict[str, float]
    diversification_ratio: float


class StressTestResult(BaseModel):
    """Stress test result."""
    scenario_name: str
    portfolio_impact_pct: float
    capital_adequacy_ratio: float
    tier1_ratio: float
    loss_estimate: float
    risk_weighted_assets: float
    breaches: list[str]


class MonteCarloResult(BaseModel):
    """Monte Carlo simulation result."""
    num_simulations: int
    mean_return: float
    std_return: float
    percentile_5: float
    percentile_25: float
    median: float
    percentile_75: float
    percentile_95: float
    probability_of_loss: float
    max_loss: float


class RiskResponse(AgentResponse):
    """Response schema for Risk Intelligence Agent."""
    
    analysis_type: str = ""
    credit_results: list[CreditScoreResult] = Field(default_factory=list)
    portfolio_results: Optional[PortfolioRiskResult] = None
    stress_test_results: list[StressTestResult] = Field(default_factory=list)
    monte_carlo_results: Optional[MonteCarloResult] = None
    risk_summary: dict[str, Any] = Field(default_factory=dict)
    regulatory_metrics: dict[str, float] = Field(default_factory=dict)
