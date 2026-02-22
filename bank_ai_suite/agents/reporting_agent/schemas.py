"""
Reporting Agent Schemas
=======================

Request/Response schemas for the Reporting & Compliance Agent.
"""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import AgentRequest, AgentResponse
from bank_ai_suite.core.config.constants import ReportType, ComplianceStandard


class FinancialData(BaseModel):
    """Financial statement input data."""
    total_assets: float = 0.0
    total_liabilities: float = 0.0
    total_equity: float = 0.0
    net_income: float = 0.0
    revenue: float = 0.0
    operating_expenses: float = 0.0
    interest_income: float = 0.0
    interest_expense: float = 0.0
    provision_for_losses: float = 0.0
    non_performing_loans: float = 0.0
    total_loans: float = 0.0
    total_deposits: float = 0.0
    tier1_capital: float = 0.0
    tier2_capital: float = 0.0
    risk_weighted_assets: float = 0.0
    liquid_assets: float = 0.0
    net_cash_outflows: float = 0.0
    period: str = "Q4 2025"


class ReportingRequest(AgentRequest):
    """Request schema for Reporting & Compliance Agent."""
    
    report_type: ReportType
    financial_data: Optional[FinancialData] = None
    compliance_standards: list[ComplianceStandard] = Field(
        default_factory=lambda: [ComplianceStandard.BASEL_III]
    )
    export_format: str = Field(default="json", description="json, pdf, excel")
    include_charts: bool = True
    period_start: Optional[str] = None
    period_end: Optional[str] = None


class FinancialRatio(BaseModel):
    """Computed financial ratio."""
    name: str
    value: float
    benchmark: Optional[float] = None
    status: str = "normal"  # normal, warning, critical
    description: str = ""


class ComplianceMetric(BaseModel):
    """Regulatory compliance metric."""
    standard: str
    metric_name: str
    current_value: float
    required_minimum: float
    is_compliant: bool
    gap: float = 0.0
    recommendation: str = ""


class ReportSection(BaseModel):
    """Section of a generated report."""
    title: str
    content: str
    data: dict[str, Any] = Field(default_factory=dict)
    charts: list[dict[str, Any]] = Field(default_factory=list)


class ReportingResponse(AgentResponse):
    """Response schema for Reporting & Compliance Agent."""
    
    report_type: str = ""
    report_title: str = ""
    sections: list[ReportSection] = Field(default_factory=list)
    financial_ratios: list[FinancialRatio] = Field(default_factory=list)
    compliance_metrics: list[ComplianceMetric] = Field(default_factory=list)
    overall_compliance: bool = True
    export_data: dict[str, Any] = Field(default_factory=dict)
