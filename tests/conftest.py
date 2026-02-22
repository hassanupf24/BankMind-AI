"""
Shared Test Fixtures
====================

Pytest fixtures used across all test modules.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import AsyncGenerator, Generator

import pytest

# Ensure the project root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


# ─── Event Loop ──────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ─── Settings Override ───────────────────────────────────────────────────────

@pytest.fixture(autouse=True)
def _set_test_env(monkeypatch):
    """Set test environment variables."""
    monkeypatch.setenv("ENVIRONMENT", "testing")
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")


# ─── Synthetic Data ──────────────────────────────────────────────────────────

@pytest.fixture
def synthetic_customers():
    """Generate synthetic customer data."""
    from bank_ai_suite.data.schemas.synthetic_data import SyntheticDataGenerator
    gen = SyntheticDataGenerator(seed=42)
    return gen.generate_customers(count=50)


@pytest.fixture
def synthetic_transactions(synthetic_customers):
    """Generate synthetic transaction data."""
    from bank_ai_suite.data.schemas.synthetic_data import SyntheticDataGenerator
    gen = SyntheticDataGenerator(seed=42)
    customer_ids = [c["customer_id"] for c in synthetic_customers]
    return gen.generate_transactions(count=200, customer_ids=customer_ids)


@pytest.fixture
def synthetic_loans():
    """Generate synthetic loan portfolio."""
    from bank_ai_suite.data.schemas.synthetic_data import SyntheticDataGenerator
    gen = SyntheticDataGenerator(seed=42)
    return gen.generate_loan_portfolio(count=50)


@pytest.fixture
def synthetic_financials():
    """Generate synthetic financial statement data."""
    from bank_ai_suite.data.schemas.synthetic_data import SyntheticDataGenerator
    gen = SyntheticDataGenerator(seed=42)
    return gen.generate_financial_statement()


# ─── Agent Instances ─────────────────────────────────────────────────────────

@pytest.fixture
def risk_agent():
    """Create a Risk Intelligence Agent."""
    from bank_ai_suite.agents.risk_agent import RiskAgent
    return RiskAgent()


@pytest.fixture
def fraud_agent():
    """Create a Fraud Detection Agent."""
    from bank_ai_suite.agents.fraud_agent import FraudAgent
    return FraudAgent()


@pytest.fixture
def reporting_agent():
    """Create a Reporting & Compliance Agent."""
    from bank_ai_suite.agents.reporting_agent import ReportingAgent
    return ReportingAgent()


@pytest.fixture
def strategy_agent():
    """Create a Strategy & Planning Agent."""
    from bank_ai_suite.agents.strategy_agent import StrategyAgent
    return StrategyAgent()


@pytest.fixture
def operations_agent():
    """Create an Operations Intelligence Agent."""
    from bank_ai_suite.agents.operations_agent import OperationsAgent
    return OperationsAgent()


@pytest.fixture
def market_agent():
    """Create a Market Intelligence Agent."""
    from bank_ai_suite.agents.market_agent import MarketAgent
    return MarketAgent()


# ─── Orchestrator ────────────────────────────────────────────────────────────

@pytest.fixture
def orchestrator(
    risk_agent, fraud_agent, reporting_agent,
    strategy_agent, operations_agent, market_agent,
):
    """Create an orchestrator with all agents registered."""
    from bank_ai_suite.core.orchestrator.engine import OrchestrationEngine
    
    orch = OrchestrationEngine()
    orch.register_agent(risk_agent)
    orch.register_agent(fraud_agent)
    orch.register_agent(reporting_agent)
    orch.register_agent(strategy_agent)
    orch.register_agent(operations_agent)
    orch.register_agent(market_agent)
    
    return orch
