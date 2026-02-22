"""
Tests for AI Agents
===================

Unit tests for all six banking intelligence agents.
"""

import pytest
import asyncio

from bank_ai_suite.core.config.constants import AgentType, RiskCategory, TaskStatus
from bank_ai_suite.agents.base_agent import AgentRequest

# Risk Agent
from bank_ai_suite.agents.risk_agent import RiskAgent
from bank_ai_suite.agents.risk_agent.schemas import (
    RiskRequest, CreditScoreInput, PortfolioRiskInput, StressTestScenario,
)

# Fraud Agent
from bank_ai_suite.agents.fraud_agent import FraudAgent
from bank_ai_suite.agents.fraud_agent.schemas import (
    FraudRequest, TransactionRecord, CustomerProfile,
)

# Reporting Agent
from bank_ai_suite.agents.reporting_agent import ReportingAgent
from bank_ai_suite.agents.reporting_agent.schemas import (
    ReportingRequest, FinancialData,
)
from bank_ai_suite.core.config.constants import ReportType, ComplianceStandard

# Strategy Agent
from bank_ai_suite.agents.strategy_agent import StrategyAgent
from bank_ai_suite.agents.strategy_agent.schemas import (
    StrategyRequest, CapitalAllocation, GrowthScenario,
)

# Operations Agent
from bank_ai_suite.agents.operations_agent import OperationsAgent
from bank_ai_suite.agents.operations_agent.schemas import (
    OperationsRequest, KPIData, ProcessMetric, CostItem,
)

# Market Agent
from bank_ai_suite.agents.market_agent import MarketAgent
from bank_ai_suite.agents.market_agent.schemas import (
    MarketRequest, CustomerData, ProductData, TimeSeriesPoint,
)


# ─── Risk Agent Tests ────────────────────────────────────────────────────────

class TestRiskAgent:
    """Test Risk Intelligence Agent."""
    
    @pytest.mark.asyncio
    async def test_agent_type(self, risk_agent):
        assert risk_agent.agent_type == AgentType.RISK
    
    @pytest.mark.asyncio
    async def test_capabilities(self, risk_agent):
        caps = risk_agent.get_capabilities()
        assert "credit_scoring" in caps
        assert "portfolio_risk_analysis" in caps
        assert "stress_testing" in caps
    
    @pytest.mark.asyncio
    async def test_credit_scoring(self, risk_agent):
        await risk_agent.initialize()
        
        request = RiskRequest(
            analysis_type="credit_scoring",
            credit_input=CreditScoreInput(
                customer_id="CUST-001",
                annual_income=85000,
                debt_to_income_ratio=0.30,
                credit_history_years=12,
                num_open_accounts=4,
                num_delinquencies=0,
                total_credit_limit=50000,
                current_balance=15000,
                employment_status="employed",
                loan_amount=25000,
            ),
        )
        
        response = await risk_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.credit_results) == 1
        
        result = response.credit_results[0]
        assert result.customer_id == "CUST-001"
        assert 300 <= result.credit_score <= 850
        assert 0 < result.probability_of_default < 1
        assert result.risk_grade in ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "CC", "C", "D"]
        assert result.recommendation != ""
    
    @pytest.mark.asyncio
    async def test_portfolio_risk(self, risk_agent):
        await risk_agent.initialize()
        
        request = RiskRequest(
            analysis_type="portfolio_risk",
            portfolio_input=PortfolioRiskInput(
                portfolio_id="PORT-001",
                asset_values=[1000000, 500000, 300000],
                asset_weights=[0.5, 0.3, 0.2],
                asset_returns=[
                    [0.01, 0.02, -0.01, 0.03, 0.01],
                    [0.02, -0.01, 0.01, 0.02, -0.02],
                    [0.03, 0.01, 0.02, -0.01, 0.02],
                ],
                confidence_level=0.95,
                holding_period_days=10,
            ),
        )
        
        response = await risk_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert response.portfolio_results is not None
        assert response.portfolio_results.value_at_risk > 0
        assert response.portfolio_results.conditional_var > 0
    
    @pytest.mark.asyncio
    async def test_stress_testing(self, risk_agent):
        await risk_agent.initialize()
        
        request = RiskRequest(
            analysis_type="stress_test",
            stress_scenarios=[
                StressTestScenario(
                    scenario_name="Global Recession",
                    gdp_shock_pct=-5.0,
                    unemployment_shock_pct=8.0,
                    interest_rate_shock_bps=200,
                ),
                StressTestScenario(
                    scenario_name="Property Crash",
                    property_price_shock_pct=-40.0,
                ),
            ],
        )
        
        response = await risk_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.stress_test_results) == 2
        assert response.stress_test_results[0].scenario_name == "Global Recession"
    
    @pytest.mark.asyncio
    async def test_monte_carlo(self, risk_agent):
        await risk_agent.initialize()
        
        request = RiskRequest(
            analysis_type="monte_carlo",
            num_simulations=1000,
        )
        
        response = await risk_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert response.monte_carlo_results is not None
        assert response.monte_carlo_results.num_simulations == 1000
    
    @pytest.mark.asyncio
    async def test_health_check(self, risk_agent):
        health = risk_agent.health_check()
        assert health.agent_type == "risk_intelligence"
        assert health.status in ["healthy", "not_initialized"]


# ─── Fraud Agent Tests ───────────────────────────────────────────────────────

class TestFraudAgent:
    """Test Fraud Detection Agent."""
    
    @pytest.mark.asyncio
    async def test_agent_type(self, fraud_agent):
        assert fraud_agent.agent_type == AgentType.FRAUD
    
    @pytest.mark.asyncio
    async def test_real_time_scoring(self, fraud_agent):
        await fraud_agent.initialize()
        
        request = FraudRequest(
            analysis_type="real_time_scoring",
            transactions=[
                TransactionRecord(
                    transaction_id="TXN-001",
                    account_id="ACC-001",
                    timestamp="2025-12-15T14:30:00Z",
                    amount=45000,
                    transaction_type="transfer",
                    location_country="NG",
                    channel="online",
                ),
            ],
            customer_profile=CustomerProfile(
                customer_id="CUST-001",
                account_id="ACC-001",
                avg_transaction_amount=500,
                avg_daily_transactions=3,
                typical_countries=["US", "UK"],
                typical_channels=["pos", "mobile"],
                account_age_days=365,
            ),
            detection_threshold=0.3,
        )
        
        response = await fraud_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert response.total_transactions_analyzed == 1
        # Should flag due to high amount + unusual country + unusual channel
        assert response.flagged_count >= 1
    
    @pytest.mark.asyncio
    async def test_behavior_modeling(self, fraud_agent):
        await fraud_agent.initialize()
        
        transactions = [
            TransactionRecord(
                transaction_id=f"TXN-{i}",
                account_id="ACC-001",
                timestamp=f"2025-12-{15+i%10}T{10+i%12}:00:00Z",
                amount=100 + i * 50,
                transaction_type="debit",
                location_country="US",
                channel="pos",
            )
            for i in range(20)
        ]
        
        request = FraudRequest(
            analysis_type="behavior_modeling",
            transactions=transactions,
            customer_profile=CustomerProfile(
                customer_id="CUST-001",
                account_id="ACC-001",
                avg_transaction_amount=300,
                typical_countries=["US"],
                typical_channels=["pos"],
            ),
        )
        
        response = await fraud_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.behavior_profiles) == 1
        assert response.behavior_profiles[0].account_id == "ACC-001"
    
    @pytest.mark.asyncio
    async def test_anomaly_detection(self, fraud_agent):
        await fraud_agent.initialize()
        
        # Create transactions with one outlier
        transactions = [
            TransactionRecord(
                transaction_id=f"TXN-{i}",
                account_id="ACC-001",
                timestamp="2025-12-15T14:00:00Z",
                amount=100 if i < 19 else 50000,  # Last one is an outlier
                transaction_type="debit",
            )
            for i in range(20)
        ]
        
        request = FraudRequest(
            analysis_type="anomaly_detection",
            transactions=transactions,
            detection_threshold=0.3,
        )
        
        response = await fraud_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert response.total_transactions_analyzed == 20


# ─── Reporting Agent Tests ───────────────────────────────────────────────────

class TestReportingAgent:
    """Test Reporting & Compliance Agent."""
    
    @pytest.mark.asyncio
    async def test_agent_type(self, reporting_agent):
        assert reporting_agent.agent_type == AgentType.REPORTING
    
    @pytest.mark.asyncio
    async def test_financial_statement(self, reporting_agent):
        await reporting_agent.initialize()
        
        request = ReportingRequest(
            report_type=ReportType.FINANCIAL_STATEMENT,
            financial_data=FinancialData(
                total_assets=10_000_000_000,
                total_liabilities=8_800_000_000,
                total_equity=1_200_000_000,
                net_income=150_000_000,
                revenue=500_000_000,
                operating_expenses=280_000_000,
                interest_income=400_000_000,
                interest_expense=150_000_000,
                total_loans=6_000_000_000,
                total_deposits=7_500_000_000,
                tier1_capital=900_000_000,
                tier2_capital=200_000_000,
                risk_weighted_assets=7_000_000_000,
                non_performing_loans=250_000_000,
                liquid_assets=2_000_000_000,
                net_cash_outflows=1_500_000_000,
                period="Q4 2025",
            ),
            compliance_standards=[ComplianceStandard.BASEL_III],
        )
        
        response = await reporting_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.financial_ratios) > 0
        assert len(response.compliance_metrics) > 0
        assert len(response.sections) > 0
        assert response.report_title != ""
    
    @pytest.mark.asyncio
    async def test_compliance_check(self, reporting_agent):
        await reporting_agent.initialize()
        
        # Create data with adequate capital
        request = ReportingRequest(
            report_type=ReportType.CAPITAL_ADEQUACY,
            financial_data=FinancialData(
                total_assets=10_000_000_000,
                tier1_capital=900_000_000,
                tier2_capital=200_000_000,
                risk_weighted_assets=7_000_000_000,
                liquid_assets=2_000_000_000,
                net_cash_outflows=1_500_000_000,
            ),
            compliance_standards=[ComplianceStandard.BASEL_III],
        )
        
        response = await reporting_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        # CAR = 1.1B / 7B = 15.7% > 8%
        assert response.overall_compliance is True


# ─── Strategy Agent Tests ────────────────────────────────────────────────────

class TestStrategyAgent:
    """Test Strategy & Planning Agent."""
    
    @pytest.mark.asyncio
    async def test_agent_type(self, strategy_agent):
        assert strategy_agent.agent_type == AgentType.STRATEGY
    
    @pytest.mark.asyncio
    async def test_capital_optimization(self, strategy_agent):
        await strategy_agent.initialize()
        
        request = StrategyRequest(
            analysis_type="capital_optimization",
            capital_allocation=CapitalAllocation(
                total_capital=500_000_000,
                business_lines=["retail", "corporate", "investment", "digital"],
                current_allocation={
                    "retail": 150_000_000,
                    "corporate": 150_000_000,
                    "investment": 100_000_000,
                    "digital": 100_000_000,
                },
                return_targets={
                    "retail": 0.10,
                    "corporate": 0.08,
                    "investment": 0.15,
                    "digital": 0.20,
                },
                risk_limits={
                    "retail": 200_000_000,
                    "corporate": 200_000_000,
                    "investment": 150_000_000,
                    "digital": 150_000_000,
                },
            ),
        )
        
        response = await strategy_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert response.optimization_results is not None
        assert len(response.optimization_results.recommended_allocation) == 4
    
    @pytest.mark.asyncio
    async def test_growth_modeling(self, strategy_agent):
        await strategy_agent.initialize()
        
        request = StrategyRequest(
            analysis_type="growth_modeling",
            growth_scenarios=[
                GrowthScenario(
                    scenario_name="Aggressive Digital",
                    growth_rate=0.15,
                    cost_growth_rate=0.08,
                    market_share_target=0.25,
                    investment_required=50_000_000,
                    time_horizon_years=5,
                ),
                GrowthScenario(
                    scenario_name="Conservative",
                    growth_rate=0.05,
                    cost_growth_rate=0.03,
                    market_share_target=0.15,
                    investment_required=20_000_000,
                    time_horizon_years=5,
                ),
            ],
            current_financials={
                "revenue": 100_000_000,
                "operating_costs": 60_000_000,
            },
        )
        
        response = await strategy_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.growth_projections) == 2
        assert response.growth_projections[0].npv != 0


# ─── Operations Agent Tests ──────────────────────────────────────────────────

class TestOperationsAgent:
    """Test Operational Intelligence Agent."""
    
    @pytest.mark.asyncio
    async def test_agent_type(self, operations_agent):
        assert operations_agent.agent_type == AgentType.OPERATIONS
    
    @pytest.mark.asyncio
    async def test_kpi_analysis(self, operations_agent):
        await operations_agent.initialize()
        
        request = OperationsRequest(
            analysis_type="kpi_analysis",
            kpi_data=[
                KPIData(metric_name="Customer Satisfaction", current_value=0.87, target_value=0.90, previous_period_value=0.85),
                KPIData(metric_name="Processing Time", current_value=4.2, target_value=3.0, previous_period_value=4.5, unit="hours"),
                KPIData(metric_name="Error Rate", current_value=0.02, target_value=0.01, previous_period_value=0.025),
            ],
        )
        
        response = await operations_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.kpi_analyses) == 3
    
    @pytest.mark.asyncio
    async def test_cost_optimization(self, operations_agent):
        await operations_agent.initialize()
        
        request = OperationsRequest(
            analysis_type="cost_optimization",
            cost_structure=[
                CostItem(category="Technology", subcategory="Infrastructure", amount=45_000_000, yoy_change=0.08),
                CostItem(category="Personnel", subcategory="Salaries", amount=120_000_000, yoy_change=0.05),
                CostItem(category="Marketing", subcategory="Digital", amount=15_000_000, yoy_change=0.12),
            ],
            total_operating_cost=240_000_000,
            total_revenue=500_000_000,
        )
        
        response = await operations_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.cost_optimizations) == 3
        assert response.total_potential_savings > 0


# ─── Market Agent Tests ──────────────────────────────────────────────────────

class TestMarketAgent:
    """Test Market & Customer Intelligence Agent."""
    
    @pytest.mark.asyncio
    async def test_agent_type(self, market_agent):
        assert market_agent.agent_type == AgentType.MARKET
    
    @pytest.mark.asyncio
    async def test_customer_segmentation(self, market_agent):
        await market_agent.initialize()
        
        customers = [
            CustomerData(
                customer_id=f"CUST-{i:03d}",
                age=25 + i,
                account_balance=10000 + i * 5000,
                num_products=1 + i % 5,
                tenure_months=6 + i * 3,
                transaction_frequency=5 + i,
                digital_engagement_score=0.2 + (i % 10) * 0.08,
                satisfaction_score=0.5 + (i % 10) * 0.05,
            )
            for i in range(30)
        ]
        
        request = MarketRequest(
            analysis_type="segmentation",
            customer_data=customers,
            num_segments=4,
        )
        
        response = await market_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.segments) > 0
        total_size = sum(s.size for s in response.segments)
        assert total_size == 30
    
    @pytest.mark.asyncio
    async def test_product_profitability(self, market_agent):
        await market_agent.initialize()
        
        request = MarketRequest(
            analysis_type="product_profitability",
            product_data=[
                ProductData(
                    product_id="P001",
                    product_name="Mortgage",
                    category="loans",
                    revenue=85_000_000,
                    cost=55_000_000,
                    num_customers=15000,
                    growth_rate=0.05,
                    churn_rate=0.03,
                ),
                ProductData(
                    product_id="P002",
                    product_name="Savings Account",
                    category="savings",
                    revenue=22_000_000,
                    cost=18_000_000,
                    num_customers=50000,
                    growth_rate=0.02,
                    churn_rate=0.08,
                ),
            ],
        )
        
        response = await market_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.product_profitability) == 2
        mortgage = response.product_profitability[0]
        assert mortgage.profit == 30_000_000
        assert mortgage.margin > 0
    
    @pytest.mark.asyncio
    async def test_forecasting(self, market_agent):
        await market_agent.initialize()
        
        request = MarketRequest(
            analysis_type="forecasting",
            time_series=[
                TimeSeriesPoint(date=f"2025-{m:02d}-01", value=100 + m * 5, label="revenue")
                for m in range(1, 13)
            ],
            forecast_periods=6,
        )
        
        response = await market_agent.execute(request)
        
        assert response.status == TaskStatus.COMPLETED
        assert len(response.forecasts) == 1
        assert len(response.forecasts[0].forecast_values) == 6
        assert response.forecasts[0].trend in ["upward", "downward", "stable"]
