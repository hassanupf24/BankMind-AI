"""
Operations Agent Schemas
========================

Request/Response schemas for the Operational Intelligence Agent.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import AgentRequest, AgentResponse


class KPIData(BaseModel):
    """Operational KPI data point."""
    metric_name: str
    current_value: float
    target_value: float
    previous_period_value: Optional[float] = None
    unit: str = ""
    category: str = "general"


class ProcessMetric(BaseModel):
    """Business process performance metric."""
    process_name: str
    average_processing_time_hours: float
    throughput_per_day: float
    error_rate: float
    automation_level: float  # 0-1
    cost_per_transaction: float
    sla_compliance_rate: float


class CostItem(BaseModel):
    """Cost structure item."""
    category: str
    subcategory: str
    amount: float
    percentage_of_total: float = 0.0
    yoy_change: float = 0.0


class OperationsRequest(AgentRequest):
    """Request for Operational Intelligence Agent."""
    
    analysis_type: str = Field(
        ...,
        description="Type: kpi_analysis, cost_optimization, process_performance"
    )
    kpi_data: list[KPIData] = Field(default_factory=list)
    process_metrics: list[ProcessMetric] = Field(default_factory=list)
    cost_structure: list[CostItem] = Field(default_factory=list)
    total_operating_cost: float = 0.0
    total_revenue: float = 0.0


class KPIAnalysis(BaseModel):
    """Analyzed KPI with insights."""
    metric_name: str
    current_value: float
    target_value: float
    achievement_rate: float
    trend: str  # improving, declining, stable
    status: str  # on_track, at_risk, off_track
    insight: str
    priority: str  # high, medium, low


class CostOptimization(BaseModel):
    """Cost optimization recommendation."""
    category: str
    current_cost: float
    optimized_cost: float
    savings: float
    savings_percentage: float
    implementation_effort: str
    recommendation: str


class ProcessInsight(BaseModel):
    """Process performance insight."""
    process_name: str
    efficiency_score: float
    bottleneck_identified: bool
    bottleneck_description: str = ""
    automation_opportunity: float
    estimated_savings: float
    recommendation: str


class OperationsResponse(AgentResponse):
    """Response from Operational Intelligence Agent."""
    
    analysis_type: str = ""
    kpi_analyses: list[KPIAnalysis] = Field(default_factory=list)
    cost_optimizations: list[CostOptimization] = Field(default_factory=list)
    process_insights: list[ProcessInsight] = Field(default_factory=list)
    total_potential_savings: float = 0.0
    operational_efficiency_score: float = 0.0
    operational_summary: dict[str, Any] = Field(default_factory=dict)
