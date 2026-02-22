"""
Strategy & Planning Agent
=========================

Capital allocation optimization, growth modeling, and scenario simulations
for strategic banking decisions.
"""

from __future__ import annotations

import logging
import math
from typing import Any

import numpy as np

from bank_ai_suite.agents.base_agent import BaseAgent
from bank_ai_suite.core.config.constants import AgentType
from .schemas import (
    StrategyRequest, StrategyResponse,
    CapitalAllocation, GrowthScenario,
    OptimizationResult, GrowthProjection, StrategicRecommendation,
)


logger = logging.getLogger("bankmind.agent.strategy")


class StrategyAgent(BaseAgent[StrategyRequest, StrategyResponse]):
    """
    Strategy & Planning Agent
    
    Capabilities:
    - Capital allocation optimization (mean-variance inspired)
    - Growth modeling with multi-year projections
    - Scenario simulation with NPV/IRR analysis  
    - Strategic recommendation generation
    """
    
    @property
    def agent_type(self) -> AgentType:
        return AgentType.STRATEGY
    
    def get_capabilities(self) -> list[str]:
        return [
            "capital_allocation_optimization",
            "growth_modeling",
            "scenario_simulation",
            "npv_irr_analysis",
            "strategic_recommendations",
        ]
    
    async def process(self, request: StrategyRequest) -> StrategyResponse:
        """Process strategy analysis request."""
        response = StrategyResponse(
            request_id=request.request_id,
            agent_type=self.agent_type.value,
            analysis_type=request.analysis_type,
        )
        
        if request.analysis_type == "capital_optimization" and request.capital_allocation:
            response.optimization_results = self._optimize_capital(
                request.capital_allocation
            )
            response.results = {"optimization": response.optimization_results.model_dump()}
        
        elif request.analysis_type == "growth_modeling":
            projections = []
            for scenario in request.growth_scenarios:
                proj = self._model_growth(scenario, request.current_financials)
                projections.append(proj)
            response.growth_projections = projections
            response.results = {
                "projections": [p.model_dump() for p in projections]
            }
        
        elif request.analysis_type == "scenario_simulation":
            projections = []
            for scenario in request.growth_scenarios:
                proj = self._model_growth(scenario, request.current_financials)
                projections.append(proj)
            response.growth_projections = projections
        
        # Generate strategic recommendations
        response.recommendations = self._generate_recommendations(
            request, response
        )
        
        response.strategic_summary = self._build_summary(response)
        
        return response
    
    def _optimize_capital(self, alloc: CapitalAllocation) -> OptimizationResult:
        """
        Optimize capital allocation across business lines.
        
        Uses a simplified mean-variance approach with return targets and risk limits.
        """
        lines = alloc.business_lines
        n = len(lines)
        total = alloc.total_capital
        
        if n == 0:
            return OptimizationResult(
                recommended_allocation={},
                expected_portfolio_return=0,
                risk_adjusted_return=0,
                improvement_vs_current=0,
                constraints_analysis={},
            )
        
        # Score each line by return vs risk
        scores: dict[str, float] = {}
        for line in lines:
            target_return = alloc.return_targets.get(line, 0.10)
            risk_limit = alloc.risk_limits.get(line, total * 0.3)
            # Higher return target with lower relative risk = better score
            risk_ratio = risk_limit / total if total > 0 else 0.3
            scores[line] = target_return / risk_ratio if risk_ratio > 0 else target_return
        
        total_score = sum(scores.values())
        
        # Allocate proportionally to scores, respecting risk limits
        recommended: dict[str, float] = {}
        for line in lines:
            raw_alloc = (scores[line] / total_score) * total if total_score > 0 else total / n
            risk_limit = alloc.risk_limits.get(line, total * 0.5)
            recommended[line] = round(min(raw_alloc, risk_limit), 2)
        
        # Redistribute any excess
        allocated = sum(recommended.values())
        if allocated < total:
            diff = total - allocated
            for line in sorted(lines, key=lambda l: scores.get(l, 0), reverse=True):
                add = min(diff, alloc.risk_limits.get(line, total) - recommended[line])
                recommended[line] += round(add, 2)
                diff -= add
                if diff <= 0:
                    break
        
        # Compute expected return
        exp_return = sum(
            (recommended[line] / total) * alloc.return_targets.get(line, 0.10)
            for line in lines
        ) if total > 0 else 0
        
        # Current return
        current_return = sum(
            (alloc.current_allocation.get(line, 0) / total) * alloc.return_targets.get(line, 0.10)
            for line in lines
        ) if total > 0 else 0
        
        # Constraints analysis
        constraints: dict[str, str] = {}
        for line in lines:
            limit = alloc.risk_limits.get(line, total * 0.5)
            if recommended[line] >= limit * 0.95:
                constraints[line] = "Near risk limit - allocation constrained"
            else:
                constraints[line] = "Within risk limits"
        
        return OptimizationResult(
            recommended_allocation=recommended,
            expected_portfolio_return=round(exp_return, 4),
            risk_adjusted_return=round(exp_return * 0.85, 4),  # Simplified risk adjustment
            improvement_vs_current=round(exp_return - current_return, 4),
            constraints_analysis=constraints,
        )
    
    def _model_growth(
        self,
        scenario: GrowthScenario,
        financials: dict[str, float],
    ) -> GrowthProjection:
        """Model multi-year growth projection."""
        base_revenue = financials.get("revenue", 100_000_000)
        base_cost = financials.get("operating_costs", 60_000_000)
        discount_rate = financials.get("cost_of_capital", 0.10)
        
        projections: list[dict[str, float]] = []
        cash_flows: list[float] = [-scenario.investment_required]
        
        for year in range(1, scenario.time_horizon_years + 1):
            revenue = base_revenue * ((1 + scenario.growth_rate) ** year)
            costs = base_cost * ((1 + scenario.cost_growth_rate) ** year)
            profit = revenue - costs
            margin = profit / revenue if revenue > 0 else 0
            
            projections.append({
                "year": year,
                "revenue": round(revenue, 2),
                "costs": round(costs, 2),
                "profit": round(profit, 2),
                "margin": round(margin, 4),
                "cumulative_profit": round(sum(
                    base_revenue * ((1 + scenario.growth_rate) ** y) -
                    base_cost * ((1 + scenario.cost_growth_rate) ** y)
                    for y in range(1, year + 1)
                ), 2),
            })
            
            cash_flows.append(profit)
        
        # NPV calculation
        npv = sum(
            cf / ((1 + discount_rate) ** i)
            for i, cf in enumerate(cash_flows)
        )
        
        # IRR approximation (Newton's method simplified)
        irr = self._compute_irr(cash_flows)
        
        # ROI
        total_profit = sum(p["profit"] for p in projections)
        roi = total_profit / scenario.investment_required if scenario.investment_required > 0 else 0
        
        # Payback period
        cumulative = 0
        payback = float(scenario.time_horizon_years)
        for i, p in enumerate(projections):
            cumulative += p["profit"]
            if cumulative >= scenario.investment_required:
                payback = i + 1 - (cumulative - scenario.investment_required) / p["profit"]
                break
        
        # Feasibility score
        feasibility = min(1.0, max(0.0,
            (0.3 if npv > 0 else 0) +
            (0.2 if irr > discount_rate else 0) +
            (0.2 if payback < scenario.time_horizon_years * 0.6 else 0) +
            (0.15 if roi > 1.0 else 0.05) +
            (0.15 if projections[-1]["margin"] > 0.15 else 0.05)
        ))
        
        return GrowthProjection(
            scenario_name=scenario.scenario_name,
            year_projections=projections,
            total_revenue_end=round(projections[-1]["revenue"], 2),
            total_profit_end=round(projections[-1]["profit"], 2),
            roi=round(roi, 4),
            payback_period_years=round(payback, 2),
            npv=round(npv, 2),
            irr=round(irr, 4),
            feasibility_score=round(feasibility, 2),
        )
    
    def _compute_irr(self, cash_flows: list[float], max_iter: int = 100) -> float:
        """Compute IRR using Newton-Raphson method."""
        rate = 0.10  # Initial guess
        
        for _ in range(max_iter):
            npv = sum(cf / ((1 + rate) ** i) for i, cf in enumerate(cash_flows))
            dnpv = sum(
                -i * cf / ((1 + rate) ** (i + 1))
                for i, cf in enumerate(cash_flows)
            )
            
            if abs(dnpv) < 1e-12:
                break
            
            rate -= npv / dnpv
            
            if abs(npv) < 0.01:
                break
        
        return max(-0.99, min(rate, 10.0))
    
    def _generate_recommendations(
        self,
        request: StrategyRequest,
        response: StrategyResponse,
    ) -> list[StrategicRecommendation]:
        """Generate strategic recommendations based on analysis."""
        recs: list[StrategicRecommendation] = []
        
        if response.optimization_results:
            opt = response.optimization_results
            if opt.improvement_vs_current > 0:
                recs.append(StrategicRecommendation(
                    priority=1,
                    category="Capital Allocation",
                    title="Rebalance Capital Allocation",
                    description=(
                        f"Optimize allocation across business lines for "
                        f"+{opt.improvement_vs_current:.2%} expected return improvement."
                    ),
                    expected_impact=f"+{opt.improvement_vs_current:.2%} portfolio return",
                    timeline="3-6 months",
                    risk_level="medium",
                ))
        
        if response.growth_projections:
            # Find best scenario
            best = max(response.growth_projections, key=lambda p: p.npv)
            recs.append(StrategicRecommendation(
                priority=2,
                category="Growth Strategy",
                title=f"Pursue '{best.scenario_name}' Growth Strategy",
                description=(
                    f"NPV: {best.npv:,.0f} | IRR: {best.irr:.1%} | "
                    f"Payback: {best.payback_period_years:.1f} years"
                ),
                expected_impact=f"ROI of {best.roi:.1%} over projection period",
                timeline=f"{best.year_projections[-1]['year']} years" if best.year_projections else "5 years",
                risk_level="medium" if best.feasibility_score > 0.6 else "high",
            ))
            
            # Warn about low-feasibility scenarios
            low_feas = [p for p in response.growth_projections if p.feasibility_score < 0.4]
            if low_feas:
                recs.append(StrategicRecommendation(
                    priority=3,
                    category="Risk Advisory",
                    title="Avoid Low-Feasibility Scenarios",
                    description=(
                        f"{len(low_feas)} scenario(s) have low feasibility scores. "
                        "Consider adjusting assumptions or investment levels."
                    ),
                    expected_impact="Risk mitigation",
                    timeline="Immediate",
                    risk_level="high",
                ))
        
        return recs
    
    def _build_summary(self, response: StrategyResponse) -> dict[str, Any]:
        """Build executive strategy summary."""
        summary: dict[str, Any] = {
            "analysis_type": response.analysis_type,
            "key_metrics": {},
            "top_recommendation": None,
        }
        
        if response.optimization_results:
            summary["key_metrics"]["expected_return"] = response.optimization_results.expected_portfolio_return
            summary["key_metrics"]["improvement"] = response.optimization_results.improvement_vs_current
        
        if response.growth_projections:
            best = max(response.growth_projections, key=lambda p: p.npv)
            summary["key_metrics"]["best_scenario_npv"] = best.npv
            summary["key_metrics"]["best_scenario_irr"] = best.irr
        
        if response.recommendations:
            top = response.recommendations[0]
            summary["top_recommendation"] = top.title
        
        return summary
