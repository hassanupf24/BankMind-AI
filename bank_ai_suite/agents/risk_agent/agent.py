"""
Risk Intelligence Agent
=======================

Performs credit scoring, portfolio risk analysis, stress testing,
and Monte Carlo simulations. Basel-aligned risk metrics.

Models: XGBoost for credit scoring, statistical models for VaR/CVaR.
"""

from __future__ import annotations

import logging
import math
import random
from typing import Any

import numpy as np

from bank_ai_suite.agents.base_agent import BaseAgent
from bank_ai_suite.core.config.constants import AgentType
from .schemas import (
    RiskRequest, RiskResponse,
    CreditScoreInput, CreditScoreResult,
    PortfolioRiskInput, PortfolioRiskResult,
    StressTestScenario, StressTestResult,
    MonteCarloResult,
)


logger = logging.getLogger("bankmind.agent.risk")


class RiskAgent(BaseAgent[RiskRequest, RiskResponse]):
    """
    Risk Intelligence Agent
    
    Capabilities:
    - Credit scoring with risk grading (PD/LGD/EAD)
    - Portfolio Value-at-Risk and Conditional VaR
    - Regulatory stress testing (Basel III/IV aligned)
    - Monte Carlo simulation for portfolio outcomes
    - SHAP-based model explainability
    """
    
    RISK_GRADES = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "CC", "C", "D"]
    
    @property
    def agent_type(self) -> AgentType:
        return AgentType.RISK
    
    def get_capabilities(self) -> list[str]:
        return [
            "credit_scoring",
            "portfolio_risk_analysis",
            "stress_testing",
            "monte_carlo_simulation",
            "risk_grading",
            "regulatory_metrics",
            "model_explainability",
        ]
    
    async def initialize(self) -> None:
        """Initialize risk models."""
        await super().initialize()
        self._credit_model_weights = self._init_credit_weights()
        logger.info("Risk models initialized")
    
    def _init_credit_weights(self) -> dict[str, float]:
        """Initialize credit scoring feature weights."""
        return {
            "annual_income": 0.15,
            "debt_to_income_ratio": -0.25,
            "credit_history_years": 0.20,
            "num_open_accounts": -0.05,
            "num_delinquencies": -0.30,
            "utilization_ratio": -0.15,
            "employment_factor": 0.10,
        }
    
    async def process(self, request: RiskRequest) -> RiskResponse:
        """Process risk analysis request."""
        response = RiskResponse(
            request_id=request.request_id,
            agent_type=self.agent_type.value,
            analysis_type=request.analysis_type,
        )
        
        if request.analysis_type == "credit_scoring" and request.credit_input:
            result = self._score_credit(request.credit_input)
            response.credit_results = [result]
            response.results = {"credit_score": result.model_dump()}
            response.explainability = {
                "method": "feature_importance",
                "factors": result.risk_factors,
            }
        
        elif request.analysis_type == "portfolio_risk" and request.portfolio_input:
            result = self._analyze_portfolio_risk(request.portfolio_input)
            response.portfolio_results = result
            response.results = {"portfolio_risk": result.model_dump()}
        
        elif request.analysis_type == "stress_test":
            results = [
                self._run_stress_test(scenario)
                for scenario in request.stress_scenarios
            ]
            response.stress_test_results = results
            response.results = {
                "stress_tests": [r.model_dump() for r in results]
            }
        
        elif request.analysis_type == "monte_carlo":
            result = self._run_monte_carlo(
                request.portfolio_input,
                request.num_simulations,
            )
            response.monte_carlo_results = result
            response.results = {"monte_carlo": result.model_dump()}
        
        # Compute regulatory metrics
        response.regulatory_metrics = self._compute_regulatory_metrics(response)
        response.risk_summary = self._generate_risk_summary(response)
        
        return response
    
    def _score_credit(self, inp: CreditScoreInput) -> CreditScoreResult:
        """
        Score credit risk for a customer.
        
        Uses a weighted scoring model (production: XGBoost).
        Returns credit score (300-850), risk grade, and PD.
        """
        utilization = (
            inp.current_balance / inp.total_credit_limit
            if inp.total_credit_limit > 0 else 1.0
        )
        
        employment_map = {
            "employed": 1.0, "self_employed": 0.8,
            "retired": 0.7, "unemployed": 0.3, "student": 0.4,
        }
        emp_factor = employment_map.get(inp.employment_status.lower(), 0.5)
        
        weights = self._credit_model_weights
        
        # Normalize features and compute raw score
        raw_score = (
            weights["annual_income"] * min(inp.annual_income / 200000, 1.0) +
            weights["debt_to_income_ratio"] * min(inp.debt_to_income_ratio, 1.0) +
            weights["credit_history_years"] * min(inp.credit_history_years / 30, 1.0) +
            weights["num_open_accounts"] * min(inp.num_open_accounts / 20, 1.0) +
            weights["num_delinquencies"] * min(inp.num_delinquencies / 10, 1.0) +
            weights["utilization_ratio"] * utilization +
            weights["employment_factor"] * emp_factor
        )
        
        # Map to credit score range (300-850)
        normalized = (raw_score + 0.5) / 1.0  # Shift to [0, 1] range
        credit_score = max(300, min(850, int(300 + normalized * 550)))
        
        # Determine risk grade
        grade_idx = max(0, min(9, int((850 - credit_score) / 55)))
        risk_grade = self.RISK_GRADES[grade_idx]
        
        # Probability of default (exponential decay from score)
        pd = max(0.001, min(0.99, math.exp(-0.008 * (credit_score - 300))))
        
        # Expected loss = PD * LGD * EAD
        lgd = 0.45  # Loss Given Default (Basel standard)
        ead = inp.loan_amount if inp.loan_amount else inp.current_balance
        expected_loss = pd * lgd * ead
        
        # Risk factors for explainability
        risk_factors = {
            "income_impact": abs(weights["annual_income"] * min(inp.annual_income / 200000, 1.0)),
            "dti_impact": abs(weights["debt_to_income_ratio"] * min(inp.debt_to_income_ratio, 1.0)),
            "history_impact": abs(weights["credit_history_years"] * min(inp.credit_history_years / 30, 1.0)),
            "delinquency_impact": abs(weights["num_delinquencies"] * min(inp.num_delinquencies / 10, 1.0)),
            "utilization_impact": abs(weights["utilization_ratio"] * utilization),
            "employment_impact": abs(weights["employment_factor"] * emp_factor),
        }
        
        # Generate recommendation
        if credit_score >= 750:
            recommendation = "Approve - Excellent credit profile. Eligible for premium rates."
        elif credit_score >= 650:
            recommendation = "Approve with conditions - Good credit. Standard rates apply."
        elif credit_score >= 550:
            recommendation = "Review required - Moderate risk. Consider collateral requirements."
        else:
            recommendation = "High risk - Manual review required. Consider declining or requiring guarantor."
        
        return CreditScoreResult(
            customer_id=inp.customer_id,
            credit_score=credit_score,
            risk_grade=risk_grade,
            probability_of_default=round(pd, 6),
            expected_loss=round(expected_loss, 2),
            risk_factors=risk_factors,
            recommendation=recommendation,
        )
    
    def _analyze_portfolio_risk(self, inp: PortfolioRiskInput) -> PortfolioRiskResult:
        """
        Analyze portfolio risk using VaR and CVaR.
        
        Uses variance-covariance method with historical returns.
        """
        returns = np.array(inp.asset_returns)
        weights = np.array(inp.asset_weights)
        values = np.array(inp.asset_values)
        
        total_value = float(np.sum(values))
        
        # Compute portfolio statistics
        mean_returns = np.mean(returns, axis=1) if returns.size > 0 else np.zeros(len(weights))
        
        if returns.shape[1] > 1:
            cov_matrix = np.cov(returns) if returns.ndim > 1 else np.eye(len(weights))
        else:
            cov_matrix = np.eye(len(weights)) * 0.01
        
        port_return = float(np.dot(weights, mean_returns))
        port_variance = float(np.dot(weights.T, np.dot(cov_matrix, weights)))
        port_vol = math.sqrt(max(port_variance, 0))
        
        # Value at Risk (parametric)
        z_score = {0.90: 1.282, 0.95: 1.645, 0.99: 2.326}
        z = z_score.get(inp.confidence_level, 1.645)
        
        scaling = math.sqrt(inp.holding_period_days)
        var = total_value * z * port_vol * scaling
        
        # Conditional VaR (Expected Shortfall)
        cvar = var * 1.4  # Approximation; production uses tail distribution
        
        # Sharpe ratio (risk-free rate = 2%)
        rf = 0.02 / 252  # Daily risk-free rate
        sharpe = (port_return - rf) / port_vol if port_vol > 0 else 0
        
        # Max drawdown from returns
        if returns.size > 0:
            cumulative = np.cumprod(1 + np.dot(weights, returns))
            peak = np.maximum.accumulate(cumulative)
            drawdown = (peak - cumulative) / peak
            max_dd = float(np.max(drawdown)) if drawdown.size > 0 else 0
        else:
            max_dd = 0
        
        # Risk decomposition by asset
        risk_decomp = {}
        for i, w in enumerate(weights):
            marginal = float(np.dot(cov_matrix[i], weights))
            risk_decomp[f"asset_{i}"] = round(w * marginal / port_variance, 4) if port_variance > 0 else 0
        
        # Diversification ratio
        weighted_vols = float(np.sum(weights * np.sqrt(np.diag(cov_matrix))))
        div_ratio = weighted_vols / port_vol if port_vol > 0 else 1.0
        
        return PortfolioRiskResult(
            portfolio_id=inp.portfolio_id,
            value_at_risk=round(var, 2),
            conditional_var=round(cvar, 2),
            volatility=round(port_vol, 6),
            sharpe_ratio=round(float(sharpe), 4),
            max_drawdown=round(max_dd, 4),
            risk_decomposition=risk_decomp,
            diversification_ratio=round(div_ratio, 4),
        )
    
    def _run_stress_test(self, scenario: StressTestScenario) -> StressTestResult:
        """
        Run a stress test scenario.
        
        Applies macro-economic shocks to estimate portfolio impact.
        """
        # Compute aggregate impact from scenario shocks
        impact = (
            scenario.gdp_shock_pct * 0.30 +
            scenario.interest_rate_shock_bps * 0.001 * 0.25 +
            scenario.unemployment_shock_pct * 0.20 +
            scenario.property_price_shock_pct * 0.15 +
            scenario.fx_shock_pct * 0.10
        )
        
        # Add custom shocks
        for _, shock_val in scenario.custom_shocks.items():
            impact += shock_val * 0.05
        
        # Capital Adequacy Ratio (target > 8%)
        base_car = 0.12  # 12% baseline
        stressed_car = max(0, base_car + impact / 100)
        
        # Tier 1 Capital Ratio (target > 6%)
        tier1 = max(0, 0.10 + impact / 150)
        
        # Risk-weighted assets change
        rwa = 1_000_000_000 * (1 - impact / 100)
        
        # Estimate loss
        loss = abs(impact / 100) * 1_000_000_000
        
        # Check regulatory breaches
        breaches = []
        if stressed_car < 0.08:
            breaches.append("Capital Adequacy Ratio below 8% minimum")
        if tier1 < 0.06:
            breaches.append("Tier 1 Capital Ratio below 6% minimum")
        if stressed_car < 0.105:
            breaches.append("Capital Conservation Buffer breached (< 10.5%)")
        
        return StressTestResult(
            scenario_name=scenario.scenario_name,
            portfolio_impact_pct=round(impact, 4),
            capital_adequacy_ratio=round(stressed_car, 4),
            tier1_ratio=round(tier1, 4),
            loss_estimate=round(loss, 2),
            risk_weighted_assets=round(rwa, 2),
            breaches=breaches,
        )
    
    def _run_monte_carlo(
        self,
        portfolio: PortfolioRiskInput | None,
        num_sims: int,
    ) -> MonteCarloResult:
        """
        Run Monte Carlo simulation for portfolio outcomes.
        
        Generates `num_sims` random return scenarios.
        """
        np.random.seed(42)
        
        if portfolio and len(portfolio.asset_returns) > 0:
            returns = np.array(portfolio.asset_returns)
            weights = np.array(portfolio.asset_weights)
            
            mean_ret = float(np.dot(weights, np.mean(returns, axis=1))) if returns.ndim > 1 else 0.05
            vol = 0.02  # Simplified
        else:
            mean_ret = 0.05
            vol = 0.15
        
        # Generate simulated returns
        simulated = np.random.normal(mean_ret, vol, num_sims)
        
        return MonteCarloResult(
            num_simulations=num_sims,
            mean_return=round(float(np.mean(simulated)), 6),
            std_return=round(float(np.std(simulated)), 6),
            percentile_5=round(float(np.percentile(simulated, 5)), 6),
            percentile_25=round(float(np.percentile(simulated, 25)), 6),
            median=round(float(np.median(simulated)), 6),
            percentile_75=round(float(np.percentile(simulated, 75)), 6),
            percentile_95=round(float(np.percentile(simulated, 95)), 6),
            probability_of_loss=round(float(np.mean(simulated < 0)), 4),
            max_loss=round(float(np.min(simulated)), 6),
        )
    
    def _compute_regulatory_metrics(self, response: RiskResponse) -> dict[str, float]:
        """Compute Basel-aligned regulatory metrics."""
        metrics: dict[str, float] = {}
        
        if response.credit_results:
            pds = [r.probability_of_default for r in response.credit_results]
            metrics["average_pd"] = round(sum(pds) / len(pds), 6)
            metrics["max_pd"] = round(max(pds), 6)
            
            els = [r.expected_loss for r in response.credit_results]
            metrics["total_expected_loss"] = round(sum(els), 2)
        
        if response.stress_test_results:
            cars = [r.capital_adequacy_ratio for r in response.stress_test_results]
            metrics["min_stressed_car"] = round(min(cars), 4)
            metrics["scenarios_with_breaches"] = sum(
                1 for r in response.stress_test_results if r.breaches
            )
        
        return metrics
    
    def _generate_risk_summary(self, response: RiskResponse) -> dict[str, Any]:
        """Generate executive risk summary."""
        summary: dict[str, Any] = {
            "analysis_type": response.analysis_type,
            "overall_risk_level": "moderate",
            "key_findings": [],
            "recommendations": [],
        }
        
        if response.credit_results:
            avg_score = sum(r.credit_score for r in response.credit_results) / len(response.credit_results)
            summary["key_findings"].append(f"Average credit score: {avg_score:.0f}")
            
            high_risk = sum(1 for r in response.credit_results if r.credit_score < 550)
            if high_risk > 0:
                summary["key_findings"].append(f"{high_risk} high-risk borrower(s) identified")
                summary["overall_risk_level"] = "high"
        
        if response.stress_test_results:
            breached = [r for r in response.stress_test_results if r.breaches]
            if breached:
                summary["overall_risk_level"] = "high"
                summary["key_findings"].append(
                    f"{len(breached)} stress scenarios breach regulatory limits"
                )
                summary["recommendations"].append(
                    "Review capital buffers and consider raising additional capital"
                )
        
        return summary
