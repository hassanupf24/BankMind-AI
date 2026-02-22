"""
API Gateway - FastAPI Application
==================================

Unified API gateway with JWT authentication, RBAC, rate limiting,
and audit logging. Routes requests to appropriate agents.
"""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, Depends, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from bank_ai_suite.core.config.settings import get_settings
from bank_ai_suite.core.config.constants import AgentType, TaskPriority, UserRole
from bank_ai_suite.core.orchestrator.engine import OrchestrationEngine
from bank_ai_suite.core.security.auth import verify_token, UserIdentity, create_access_token
from bank_ai_suite.core.security.rbac import RBACManager
from bank_ai_suite.core.security.audit import AuditLogger

from bank_ai_suite.agents.risk_agent import RiskAgent
from bank_ai_suite.agents.fraud_agent import FraudAgent
from bank_ai_suite.agents.reporting_agent import ReportingAgent
from bank_ai_suite.agents.strategy_agent import StrategyAgent
from bank_ai_suite.agents.operations_agent import OperationsAgent
from bank_ai_suite.agents.market_agent import MarketAgent

from bank_ai_suite.agents.risk_agent.schemas import RiskRequest
from bank_ai_suite.agents.fraud_agent.schemas import FraudRequest
from bank_ai_suite.agents.reporting_agent.schemas import ReportingRequest
from bank_ai_suite.agents.strategy_agent.schemas import StrategyRequest
from bank_ai_suite.agents.operations_agent.schemas import OperationsRequest
from bank_ai_suite.agents.market_agent.schemas import MarketRequest


logger = logging.getLogger("bankmind.api")

# ─── Global State ────────────────────────────────────────────────────────────

orchestrator: OrchestrationEngine | None = None
audit_logger = AuditLogger()
rbac = RBACManager()


# ─── Lifespan ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    global orchestrator
    
    logger.info("🏦 BankMind AI Suite starting up...")
    
    # Initialize orchestrator with all agents
    orchestrator = OrchestrationEngine()
    orchestrator.register_agent(RiskAgent())
    orchestrator.register_agent(FraudAgent())
    orchestrator.register_agent(ReportingAgent())
    orchestrator.register_agent(StrategyAgent())
    orchestrator.register_agent(OperationsAgent())
    orchestrator.register_agent(MarketAgent())
    
    await orchestrator.initialize_all()
    
    logger.info("✅ All agents initialized. API Gateway ready.")
    
    yield
    
    # Shutdown
    if orchestrator:
        await orchestrator.shutdown_all()
    logger.info("🛑 BankMind AI Suite shut down.")


# ─── FastAPI App ─────────────────────────────────────────────────────────────

app = FastAPI(
    title="BankMind AI Suite",
    description=(
        "Open-Source Multi-Agent Banking Intelligence System. "
        "Provides AI-powered financial analysis, risk modeling, fraud detection, "
        "strategic planning, regulatory reporting, and market intelligence."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS Middleware
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.security.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Middleware ───────────────────────────────────────────────────────────────

@app.middleware("http")
async def audit_middleware(request: Request, call_next):
    """Audit logging middleware for all requests."""
    start = time.perf_counter()
    
    response = await call_next(request)
    
    duration = (time.perf_counter() - start) * 1000
    
    audit_logger.log(
        action="api_request",
        resource_type="api",
        resource_id=str(request.url.path),
        ip_address=request.client.host if request.client else None,
        method=request.method,
        status_code=response.status_code,
        duration_ms=round(duration, 1),
    )
    
    return response


# ─── Dependencies ────────────────────────────────────────────────────────────

async def get_current_user(
    authorization: str = Header(default=""),
) -> UserIdentity:
    """Extract and verify user from JWT token."""
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    token = authorization.replace("Bearer ", "")
    
    try:
        return verify_token(token)
    except Exception as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {e}")


def get_orchestrator() -> OrchestrationEngine:
    """Get the orchestrator instance."""
    if orchestrator is None:
        raise HTTPException(status_code=503, detail="System not initialized")
    return orchestrator


# ─── Health & System Endpoints ───────────────────────────────────────────────

@app.get("/", tags=["System"])
async def root():
    """API root - system information."""
    return {
        "name": "BankMind AI Suite",
        "version": "1.0.0",
        "status": "operational",
        "description": "Open-Source Multi-Agent Banking Intelligence System",
    }


@app.get("/health", tags=["System"])
async def health_check(orch: OrchestrationEngine = Depends(get_orchestrator)):
    """System health check."""
    agents = orch.list_agents()
    return {
        "status": "healthy",
        "agents": len(agents),
        "agent_details": agents,
    }


@app.get("/metrics", tags=["System"])
async def system_metrics(orch: OrchestrationEngine = Depends(get_orchestrator)):
    """Get system performance metrics."""
    return orch.get_metrics()


# ─── Authentication ──────────────────────────────────────────────────────────

@app.post("/auth/token", tags=["Authentication"])
async def generate_token(
    username: str,
    role: str = "analyst",
):
    """
    Generate a JWT access token.
    
    In production: This would validate against an identity provider.
    """
    try:
        user_role = UserRole(role)
    except ValueError:
        raise HTTPException(400, f"Invalid role. Options: {[r.value for r in UserRole]}")
    
    token = create_access_token(
        user_id=username,
        role=user_role,
    )
    
    audit_logger.log_authentication(
        user_id=username,
        event_type="token_generation",
        success=True,
    )
    
    return {"access_token": token, "token_type": "bearer", "role": role}


# ─── Agent Endpoints ─────────────────────────────────────────────────────────

@app.post("/agents/risk/analyze", tags=["Risk Intelligence"])
async def risk_analysis(
    request: RiskRequest,
    orch: OrchestrationEngine = Depends(get_orchestrator),
    current_user: UserIdentity = Depends(get_current_user),
):
    """
    Execute risk analysis.
    
    Supports: credit_scoring, portfolio_risk, stress_test, monte_carlo
    """
    rbac.check_agent_access(current_user.role, AgentType.RISK)
    
    task = await orch.submit_task(
        agent_type=AgentType.RISK,
        request=request,
        priority=TaskPriority(request.priority),
        user_id=current_user.user_id,
    )
    
    return task.response_data


@app.post("/agents/fraud/detect", tags=["Fraud Detection"])
async def fraud_detection(
    request: FraudRequest,
    orch: OrchestrationEngine = Depends(get_orchestrator),
    current_user: UserIdentity = Depends(get_current_user),
):
    """
    Execute fraud detection analysis.
    
    Supports: real_time_scoring, batch_analysis, behavior_modeling, anomaly_detection
    """
    rbac.check_agent_access(current_user.role, AgentType.FRAUD)
    
    task = await orch.submit_task(
        agent_type=AgentType.FRAUD,
        request=request,
        priority=TaskPriority(request.priority),
        user_id=current_user.user_id,
    )
    
    return task.response_data


@app.post("/agents/reporting/generate", tags=["Reporting & Compliance"])
async def generate_report(
    request: ReportingRequest,
    orch: OrchestrationEngine = Depends(get_orchestrator),
    current_user: UserIdentity = Depends(get_current_user),
):
    """
    Generate compliance and financial reports.
    
    Supports: financial_statement, risk_assessment, capital_adequacy, etc.
    """
    rbac.check_agent_access(current_user.role, AgentType.REPORTING)
    
    task = await orch.submit_task(
        agent_type=AgentType.REPORTING,
        request=request,
        priority=TaskPriority(request.priority),
        user_id=current_user.user_id,
    )
    
    return task.response_data


@app.post("/agents/strategy/analyze", tags=["Strategy & Planning"])
async def strategy_analysis(
    request: StrategyRequest,
    orch: OrchestrationEngine = Depends(get_orchestrator),
    current_user: UserIdentity = Depends(get_current_user),
):
    """
    Execute strategic analysis.
    
    Supports: capital_optimization, growth_modeling, scenario_simulation
    """
    rbac.check_agent_access(current_user.role, AgentType.STRATEGY)
    
    task = await orch.submit_task(
        agent_type=AgentType.STRATEGY,
        request=request,
        priority=TaskPriority(request.priority),
        user_id=current_user.user_id,
    )
    
    return task.response_data


@app.post("/agents/operations/analyze", tags=["Operational Intelligence"])
async def operations_analysis(
    request: OperationsRequest,
    orch: OrchestrationEngine = Depends(get_orchestrator),
    current_user: UserIdentity = Depends(get_current_user),
):
    """
    Execute operational analysis.
    
    Supports: kpi_analysis, cost_optimization, process_performance
    """
    rbac.check_agent_access(current_user.role, AgentType.OPERATIONS)
    
    task = await orch.submit_task(
        agent_type=AgentType.OPERATIONS,
        request=request,
        priority=TaskPriority(request.priority),
        user_id=current_user.user_id,
    )
    
    return task.response_data


@app.post("/agents/market/analyze", tags=["Market Intelligence"])
async def market_analysis(
    request: MarketRequest,
    orch: OrchestrationEngine = Depends(get_orchestrator),
    current_user: UserIdentity = Depends(get_current_user),
):
    """
    Execute market & customer intelligence analysis.
    
    Supports: segmentation, product_profitability, forecasting
    """
    rbac.check_agent_access(current_user.role, AgentType.MARKET)
    
    task = await orch.submit_task(
        agent_type=AgentType.MARKET,
        request=request,
        priority=TaskPriority(request.priority),
        user_id=current_user.user_id,
    )
    
    return task.response_data


# ─── Error Handlers ──────────────────────────────────────────────────────────

@app.exception_handler(PermissionError)
async def permission_error_handler(request: Request, exc: PermissionError):
    return JSONResponse(
        status_code=403,
        content={"detail": str(exc)},
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)},
    )
