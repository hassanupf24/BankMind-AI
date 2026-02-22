"""
Reporting & Compliance Agent
=============================

Generates automated financial statements, Basel-style capital metrics,
and audit-ready compliance reports.
"""

from __future__ import annotations

import logging
from typing import Any

from bank_ai_suite.agents.base_agent import BaseAgent
from bank_ai_suite.core.config.constants import AgentType, ComplianceStandard
from .schemas import (
    ReportingRequest, ReportingResponse,
    FinancialData, FinancialRatio, ComplianceMetric, ReportSection,
)


logger = logging.getLogger("bankmind.agent.reporting")


class ReportingAgent(BaseAgent[ReportingRequest, ReportingResponse]):
    """
    Reporting & Compliance Agent
    
    Capabilities:
    - Automated financial statement generation (Balance Sheet, P&L)
    - Basel III/IV capital adequacy reporting
    - Key financial ratio computation (CAMELS framework)
    - Compliance gap analysis
    - Audit-ready report export (PDF/Excel-ready JSON)
    """
    
    @property
    def agent_type(self) -> AgentType:
        return AgentType.REPORTING
    
    def get_capabilities(self) -> list[str]:
        return [
            "financial_statement_generation",
            "capital_adequacy_reporting",
            "ratio_analysis",
            "compliance_gap_analysis",
            "audit_report_generation",
            "regulatory_metrics",
            "export_pdf_excel",
        ]
    
    async def process(self, request: ReportingRequest) -> ReportingResponse:
        """Process reporting request."""
        response = ReportingResponse(
            request_id=request.request_id,
            agent_type=self.agent_type.value,
            report_type=request.report_type.value,
        )
        
        fd = request.financial_data or FinancialData()
        
        # Compute financial ratios
        response.financial_ratios = self._compute_ratios(fd)
        
        # Compute compliance metrics
        for standard in request.compliance_standards:
            metrics = self._compute_compliance_metrics(fd, standard)
            response.compliance_metrics.extend(metrics)
        
        response.overall_compliance = all(m.is_compliant for m in response.compliance_metrics)
        
        # Generate report sections
        response.sections = self._generate_report_sections(
            request.report_type.value, fd, response.financial_ratios,
            response.compliance_metrics,
        )
        
        response.report_title = self._get_report_title(request.report_type.value, fd.period)
        
        # Prepare export data
        response.export_data = {
            "report_title": response.report_title,
            "period": fd.period,
            "ratios": [r.model_dump() for r in response.financial_ratios],
            "compliance": [m.model_dump() for m in response.compliance_metrics],
            "overall_compliant": response.overall_compliance,
        }
        
        response.results = response.export_data
        
        return response
    
    def _compute_ratios(self, fd: FinancialData) -> list[FinancialRatio]:
        """Compute CAMELS+ financial ratios."""
        ratios: list[FinancialRatio] = []
        
        # Capital Adequacy
        if fd.risk_weighted_assets > 0:
            car = (fd.tier1_capital + fd.tier2_capital) / fd.risk_weighted_assets
            ratios.append(FinancialRatio(
                name="Capital Adequacy Ratio (CAR)",
                value=round(car, 4),
                benchmark=0.08,
                status="normal" if car >= 0.08 else "critical",
                description="Total capital / Risk-weighted assets. Min 8% (Basel III).",
            ))
            
            tier1_ratio = fd.tier1_capital / fd.risk_weighted_assets
            ratios.append(FinancialRatio(
                name="Tier 1 Capital Ratio",
                value=round(tier1_ratio, 4),
                benchmark=0.06,
                status="normal" if tier1_ratio >= 0.06 else "critical",
                description="Tier 1 capital / RWA. Min 6% (Basel III).",
            ))
        
        # Asset Quality
        if fd.total_loans > 0:
            npl_ratio = fd.non_performing_loans / fd.total_loans
            ratios.append(FinancialRatio(
                name="NPL Ratio",
                value=round(npl_ratio, 4),
                benchmark=0.05,
                status="normal" if npl_ratio <= 0.05 else "warning",
                description="Non-performing loans / Total loans.",
            ))
        
        # Profitability
        if fd.total_assets > 0:
            roa = fd.net_income / fd.total_assets
            ratios.append(FinancialRatio(
                name="Return on Assets (ROA)",
                value=round(roa, 4),
                benchmark=0.01,
                status="normal" if roa >= 0.005 else "warning",
                description="Net income / Total assets.",
            ))
        
        if fd.total_equity > 0:
            roe = fd.net_income / fd.total_equity
            ratios.append(FinancialRatio(
                name="Return on Equity (ROE)",
                value=round(roe, 4),
                benchmark=0.10,
                status="normal" if roe >= 0.08 else "warning",
                description="Net income / Total equity.",
            ))
        
        # Efficiency
        if fd.revenue > 0:
            efficiency = fd.operating_expenses / fd.revenue
            ratios.append(FinancialRatio(
                name="Cost-to-Income Ratio",
                value=round(efficiency, 4),
                benchmark=0.55,
                status="normal" if efficiency <= 0.60 else "warning",
                description="Operating expenses / Revenue. Lower is better.",
            ))
        
        # Net Interest Margin
        if fd.total_assets > 0:
            nim = (fd.interest_income - fd.interest_expense) / fd.total_assets
            ratios.append(FinancialRatio(
                name="Net Interest Margin (NIM)",
                value=round(nim, 4),
                benchmark=0.03,
                status="normal" if nim >= 0.02 else "warning",
                description="(Interest income - Interest expense) / Total assets.",
            ))
        
        # Liquidity
        if fd.net_cash_outflows > 0:
            lcr = fd.liquid_assets / fd.net_cash_outflows
            ratios.append(FinancialRatio(
                name="Liquidity Coverage Ratio (LCR)",
                value=round(lcr, 4),
                benchmark=1.0,
                status="normal" if lcr >= 1.0 else "critical",
                description="High-quality liquid assets / Net cash outflows (30-day).",
            ))
        
        # Leverage
        if fd.total_assets > 0:
            leverage = fd.total_liabilities / fd.total_assets
            ratios.append(FinancialRatio(
                name="Leverage Ratio",
                value=round(leverage, 4),
                benchmark=0.90,
                status="normal" if leverage <= 0.90 else "warning",
                description="Total liabilities / Total assets.",
            ))
        
        # Loan-to-Deposit
        if fd.total_deposits > 0:
            ltd = fd.total_loans / fd.total_deposits
            ratios.append(FinancialRatio(
                name="Loan-to-Deposit Ratio",
                value=round(ltd, 4),
                benchmark=0.80,
                status="normal" if ltd <= 0.85 else "warning",
                description="Total loans / Total deposits.",
            ))
        
        return ratios
    
    def _compute_compliance_metrics(
        self,
        fd: FinancialData,
        standard: ComplianceStandard,
    ) -> list[ComplianceMetric]:
        """Compute compliance metrics for a regulatory standard."""
        metrics: list[ComplianceMetric] = []
        
        if standard in (ComplianceStandard.BASEL_III, ComplianceStandard.BASEL_IV):
            # Minimum Capital Requirements
            if fd.risk_weighted_assets > 0:
                car = (fd.tier1_capital + fd.tier2_capital) / fd.risk_weighted_assets
                metrics.append(ComplianceMetric(
                    standard=standard.value,
                    metric_name="Minimum Capital Ratio",
                    current_value=round(car, 4),
                    required_minimum=0.08,
                    is_compliant=car >= 0.08,
                    gap=round(max(0, 0.08 - car), 4),
                    recommendation=(
                        "Adequate" if car >= 0.08
                        else "Raise additional capital to meet 8% minimum"
                    ),
                ))
                
                # Capital Conservation Buffer (2.5%)
                metrics.append(ComplianceMetric(
                    standard=standard.value,
                    metric_name="Capital Conservation Buffer",
                    current_value=round(max(0, car - 0.08), 4),
                    required_minimum=0.025,
                    is_compliant=car >= 0.105,
                    gap=round(max(0, 0.105 - car), 4),
                    recommendation=(
                        "Buffer adequate" if car >= 0.105
                        else "Partially in buffer zone - restrict dividends"
                    ),
                ))
                
                # Tier 1 Minimum
                t1_ratio = fd.tier1_capital / fd.risk_weighted_assets
                metrics.append(ComplianceMetric(
                    standard=standard.value,
                    metric_name="Tier 1 Capital Minimum",
                    current_value=round(t1_ratio, 4),
                    required_minimum=0.06,
                    is_compliant=t1_ratio >= 0.06,
                    gap=round(max(0, 0.06 - t1_ratio), 4),
                    recommendation=(
                        "Compliant" if t1_ratio >= 0.06
                        else "Increase Tier 1 capital (CET1 + AT1)"
                    ),
                ))
            
            # LCR
            if fd.net_cash_outflows > 0:
                lcr = fd.liquid_assets / fd.net_cash_outflows
                metrics.append(ComplianceMetric(
                    standard=standard.value,
                    metric_name="Liquidity Coverage Ratio",
                    current_value=round(lcr, 4),
                    required_minimum=1.0,
                    is_compliant=lcr >= 1.0,
                    gap=round(max(0, 1.0 - lcr), 4),
                    recommendation=(
                        "LCR adequate" if lcr >= 1.0
                        else "Increase HQLA holdings or reduce cash outflow commitments"
                    ),
                ))
        
        return metrics
    
    def _generate_report_sections(
        self,
        report_type: str,
        fd: FinancialData,
        ratios: list[FinancialRatio],
        compliance: list[ComplianceMetric],
    ) -> list[ReportSection]:
        """Generate structured report sections."""
        sections: list[ReportSection] = []
        
        # Executive Summary
        non_compliant = [m for m in compliance if not m.is_compliant]
        warning_ratios = [r for r in ratios if r.status in ("warning", "critical")]
        
        sections.append(ReportSection(
            title="Executive Summary",
            content=(
                f"Report Period: {fd.period}. "
                f"{'All regulatory requirements met.' if not non_compliant else f'{len(non_compliant)} compliance gap(s) identified.'} "
                f"{len(warning_ratios)} financial ratio(s) require attention."
            ),
            data={
                "total_assets": fd.total_assets,
                "total_equity": fd.total_equity,
                "net_income": fd.net_income,
                "compliance_status": "compliant" if not non_compliant else "non_compliant",
            },
        ))
        
        # Balance Sheet Summary
        sections.append(ReportSection(
            title="Balance Sheet Summary",
            content="Summary of assets, liabilities, and equity position.",
            data={
                "total_assets": fd.total_assets,
                "total_liabilities": fd.total_liabilities,
                "total_equity": fd.total_equity,
                "total_loans": fd.total_loans,
                "total_deposits": fd.total_deposits,
                "equity_to_assets": round(fd.total_equity / fd.total_assets, 4) if fd.total_assets > 0 else 0,
            },
        ))
        
        # Key Financial Ratios
        sections.append(ReportSection(
            title="Key Financial Ratios",
            content="CAMELS framework analysis of key banking ratios.",
            data={"ratios": [r.model_dump() for r in ratios]},
        ))
        
        # Compliance Status
        sections.append(ReportSection(
            title="Regulatory Compliance Status",
            content=(
                f"Analysis against {len(set(m.standard for m in compliance))} "
                f"regulatory standard(s). {len(non_compliant)} gap(s) found."
            ),
            data={
                "metrics": [m.model_dump() for m in compliance],
                "gaps": [m.model_dump() for m in non_compliant],
            },
        ))
        
        # Recommendations
        recs = []
        for m in non_compliant:
            recs.append(f"[{m.standard}] {m.metric_name}: {m.recommendation}")
        for r in warning_ratios:
            recs.append(f"[Ratio] {r.name}: Currently {r.value:.4f} vs benchmark {r.benchmark}")
        
        sections.append(ReportSection(
            title="Recommendations & Action Items",
            content="Priority actions for management attention.",
            data={"recommendations": recs},
        ))
        
        return sections
    
    def _get_report_title(self, report_type: str, period: str) -> str:
        """Generate title for the report."""
        titles = {
            "financial_statement": f"Financial Statement Report - {period}",
            "risk_assessment": f"Risk Assessment Report - {period}",
            "capital_adequacy": f"Capital Adequacy Report (Basel) - {period}",
            "fraud_summary": f"Fraud Detection Summary - {period}",
            "operations_kpi": f"Operational KPI Report - {period}",
            "executive_summary": f"Executive Summary Report - {period}",
        }
        return titles.get(report_type, f"Banking Report - {period}")
