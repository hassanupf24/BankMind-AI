"""
Operational Intelligence Agent
===============================

KPI analysis, cost structure optimization, and process performance metrics.
"""

from __future__ import annotations

import logging
from typing import Any

from bank_ai_suite.agents.base_agent import BaseAgent
from bank_ai_suite.core.config.constants import AgentType
from .schemas import (
    OperationsRequest, OperationsResponse,
    KPIData, ProcessMetric, CostItem,
    KPIAnalysis, CostOptimization, ProcessInsight,
)


logger = logging.getLogger("bankmind.agent.operations")


class OperationsAgent(BaseAgent[OperationsRequest, OperationsResponse]):
    """
    Operational Intelligence Agent
    
    Capabilities:
    - KPI tracking and trend analysis
    - Cost structure optimization
    - Process performance benchmarking
    - Automation opportunity identification
    - Efficiency scoring
    """
    
    @property
    def agent_type(self) -> AgentType:
        return AgentType.OPERATIONS
    
    def get_capabilities(self) -> list[str]:
        return [
            "kpi_analysis",
            "cost_optimization",
            "process_performance",
            "automation_identification",
            "efficiency_scoring",
        ]
    
    async def process(self, request: OperationsRequest) -> OperationsResponse:
        """Process operations analysis request."""
        response = OperationsResponse(
            request_id=request.request_id,
            agent_type=self.agent_type.value,
            analysis_type=request.analysis_type,
        )
        
        if request.analysis_type == "kpi_analysis" and request.kpi_data:
            response.kpi_analyses = [
                self._analyze_kpi(kpi) for kpi in request.kpi_data
            ]
        
        elif request.analysis_type == "cost_optimization" and request.cost_structure:
            response.cost_optimizations = self._optimize_costs(
                request.cost_structure, request.total_operating_cost
            )
            response.total_potential_savings = sum(
                c.savings for c in response.cost_optimizations
            )
        
        elif request.analysis_type == "process_performance" and request.process_metrics:
            response.process_insights = [
                self._analyze_process(pm) for pm in request.process_metrics
            ]
        
        # Compute overall efficiency score
        response.operational_efficiency_score = self._compute_efficiency_score(
            request, response
        )
        
        response.operational_summary = self._build_summary(response)
        response.results = response.operational_summary
        
        return response
    
    def _analyze_kpi(self, kpi: KPIData) -> KPIAnalysis:
        """Analyze a single KPI against target."""
        achievement = (
            kpi.current_value / kpi.target_value
            if kpi.target_value != 0 else 0
        )
        
        # Determine trend
        if kpi.previous_period_value is not None:
            change = kpi.current_value - kpi.previous_period_value
            if abs(change) < kpi.target_value * 0.02:
                trend = "stable"
            elif change > 0:
                trend = "improving"
            else:
                trend = "declining"
        else:
            trend = "stable"
        
        # Status
        if achievement >= 0.95:
            status = "on_track"
            priority = "low"
        elif achievement >= 0.80:
            status = "at_risk"
            priority = "medium"
        else:
            status = "off_track"
            priority = "high"
        
        # Insight generation
        gap = kpi.target_value - kpi.current_value
        if status == "on_track":
            insight = f"{kpi.metric_name} is on target ({achievement:.0%} achievement)."
        elif status == "at_risk":
            insight = (
                f"{kpi.metric_name} is at risk. Gap of {gap:.2f} {kpi.unit} to target. "
                f"Trend is {trend}."
            )
        else:
            insight = (
                f"{kpi.metric_name} significantly off-track ({achievement:.0%}). "
                f"Immediate intervention recommended."
            )
        
        return KPIAnalysis(
            metric_name=kpi.metric_name,
            current_value=kpi.current_value,
            target_value=kpi.target_value,
            achievement_rate=round(achievement, 4),
            trend=trend,
            status=status,
            insight=insight,
            priority=priority,
        )
    
    def _optimize_costs(
        self,
        costs: list[CostItem],
        total_cost: float,
    ) -> list[CostOptimization]:
        """Identify cost optimization opportunities."""
        optimizations: list[CostOptimization] = []
        
        # Category-specific optimization potential
        optimization_potential = {
            "technology": 0.15,
            "personnel": 0.08,
            "operations": 0.12,
            "compliance": 0.05,
            "marketing": 0.20,
            "facilities": 0.10,
            "outsourcing": 0.18,
            "general": 0.10,
        }
        
        for cost in costs:
            potential = optimization_potential.get(
                cost.category.lower(), 0.10
            )
            
            savings = cost.amount * potential
            optimized = cost.amount - savings
            
            # Generate specific recommendation
            if cost.category.lower() == "technology":
                rec = "Consolidate systems, migrate to cloud, automate manual processes."
                effort = "medium"
            elif cost.category.lower() == "personnel":
                rec = "Optimize workforce allocation, invest in training, reduce turnover."
                effort = "high"
            elif cost.category.lower() == "operations":
                rec = "Streamline processes, implement RPA, reduce cycle times."
                effort = "medium"
            elif cost.category.lower() == "marketing":
                rec = "Shift to digital channels, optimize campaign ROI, use analytics."
                effort = "low"
            else:
                rec = f"Review {cost.category} spending for efficiency gains."
                effort = "medium"
            
            optimizations.append(CostOptimization(
                category=cost.category,
                current_cost=round(cost.amount, 2),
                optimized_cost=round(optimized, 2),
                savings=round(savings, 2),
                savings_percentage=round(potential * 100, 1),
                implementation_effort=effort,
                recommendation=rec,
            ))
        
        return sorted(optimizations, key=lambda x: x.savings, reverse=True)
    
    def _analyze_process(self, pm: ProcessMetric) -> ProcessInsight:
        """Analyze process performance and identify improvements."""
        # Efficiency score (0-1) based on multiple factors
        time_score = max(0, 1 - pm.average_processing_time_hours / 24)
        error_score = max(0, 1 - pm.error_rate * 10)
        sla_score = pm.sla_compliance_rate
        automation_score = pm.automation_level
        
        efficiency = (
            time_score * 0.25 +
            error_score * 0.25 +
            sla_score * 0.25 +
            automation_score * 0.25
        )
        
        # Identify bottlenecks
        bottleneck = False
        bottleneck_desc = ""
        
        if pm.error_rate > 0.05:
            bottleneck = True
            bottleneck_desc = f"High error rate ({pm.error_rate:.1%}) - quality control issue."
        elif pm.average_processing_time_hours > 8:
            bottleneck = True
            bottleneck_desc = f"Long processing time ({pm.average_processing_time_hours:.1f}h) - workflow bottleneck."
        elif pm.sla_compliance_rate < 0.90:
            bottleneck = True
            bottleneck_desc = f"SLA compliance below 90% ({pm.sla_compliance_rate:.0%}) - capacity constraint."
        
        # Automation opportunity
        auto_opportunity = max(0, 1 - pm.automation_level)
        estimated_savings = pm.cost_per_transaction * pm.throughput_per_day * 365 * auto_opportunity * 0.3
        
        # Recommendation
        if efficiency > 0.8:
            rec = f"{pm.process_name} is performing well. Monitor for consistency."
        elif auto_opportunity > 0.5:
            rec = f"Automate {pm.process_name} - {auto_opportunity:.0%} automation potential."
        elif bottleneck:
            rec = f"Address bottleneck in {pm.process_name}: {bottleneck_desc}"
        else:
            rec = f"Optimize {pm.process_name} workflow to improve throughput and reduce errors."
        
        return ProcessInsight(
            process_name=pm.process_name,
            efficiency_score=round(efficiency, 4),
            bottleneck_identified=bottleneck,
            bottleneck_description=bottleneck_desc,
            automation_opportunity=round(auto_opportunity, 4),
            estimated_savings=round(estimated_savings, 2),
            recommendation=rec,
        )
    
    def _compute_efficiency_score(
        self,
        request: OperationsRequest,
        response: OperationsResponse,
    ) -> float:
        """Compute overall operational efficiency score."""
        scores: list[float] = []
        
        if response.kpi_analyses:
            kpi_avg = sum(k.achievement_rate for k in response.kpi_analyses) / len(response.kpi_analyses)
            scores.append(kpi_avg)
        
        if response.process_insights:
            proc_avg = sum(p.efficiency_score for p in response.process_insights) / len(response.process_insights)
            scores.append(proc_avg)
        
        if request.total_revenue > 0 and request.total_operating_cost > 0:
            cost_efficiency = 1 - (request.total_operating_cost / request.total_revenue)
            scores.append(max(0, cost_efficiency))
        
        return round(sum(scores) / len(scores), 4) if scores else 0.5
    
    def _build_summary(self, response: OperationsResponse) -> dict[str, Any]:
        """Build operational summary."""
        return {
            "analysis_type": response.analysis_type,
            "efficiency_score": response.operational_efficiency_score,
            "total_potential_savings": response.total_potential_savings,
            "kpi_summary": {
                "total": len(response.kpi_analyses),
                "on_track": sum(1 for k in response.kpi_analyses if k.status == "on_track"),
                "at_risk": sum(1 for k in response.kpi_analyses if k.status == "at_risk"),
                "off_track": sum(1 for k in response.kpi_analyses if k.status == "off_track"),
            } if response.kpi_analyses else {},
            "process_summary": {
                "total": len(response.process_insights),
                "bottlenecks": sum(1 for p in response.process_insights if p.bottleneck_identified),
                "avg_efficiency": round(
                    sum(p.efficiency_score for p in response.process_insights) / len(response.process_insights), 4
                ) if response.process_insights else 0,
            } if response.process_insights else {},
        }
