"""
Strategy Agent Schemas
======================

Request/Response schemas for the Strategy & Planning Agent.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import AgentRequest, AgentResponse


class CapitalAllocation(BaseModel):
    """Capital allocation input."""
    total_capital: float
    business_lines: list[str]
    current_allocation: dict[str, float]  # line -> amount
    return_targets: dict[str, float]  # line -> target ROE
    risk_limits: dict[str, float]  # line -> max risk exposure


class GrowthScenario(BaseModel):
    """Growth modeling scenario."""
    scenario_name: str
    growth_rate: float  # Annual
    cost_growth_rate: float
    market_share_target: float
    investment_required: float
    time_horizon_years: int = 5
    assumptions: dict[str, Any] = Field(default_factory=dict)


class StrategyRequest(AgentRequest):
    """Request for Strategy & Planning Agent."""
    
    analysis_type: str = Field(
        ...,
        description="Type: capital_optimization, growth_modeling, scenario_simulation"
    )
    capital_allocation: Optional[CapitalAllocation] = None
    growth_scenarios: list[GrowthScenario] = Field(default_factory=list)
    current_financials: dict[str, float] = Field(default_factory=dict)
    strategic_goals: list[str] = Field(default_factory=list)


class OptimizationResult(BaseModel):
    """Capital allocation optimization result."""
    recommended_allocation: dict[str, float]
    expected_portfolio_return: float
    risk_adjusted_return: float
    improvement_vs_current: float
    constraints_analysis: dict[str, str]


class GrowthProjection(BaseModel):
    """Growth projection result."""
    scenario_name: str
    year_projections: list[dict[str, float]]
    total_revenue_end: float
    total_profit_end: float
    roi: float
    payback_period_years: float
    npv: float
    irr: float
    feasibility_score: float


class StrategicRecommendation(BaseModel):
    """Strategic recommendation."""
    priority: int
    category: str
    title: str
    description: str
    expected_impact: str
    timeline: str
    risk_level: str


class StrategyResponse(AgentResponse):
    """Response from Strategy & Planning Agent."""
    
    analysis_type: str = ""
    optimization_results: Optional[OptimizationResult] = None
    growth_projections: list[GrowthProjection] = Field(default_factory=list)
    recommendations: list[StrategicRecommendation] = Field(default_factory=list)
    strategic_summary: dict[str, Any] = Field(default_factory=dict)
