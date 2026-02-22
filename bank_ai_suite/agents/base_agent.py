"""
Base Agent Framework
====================

Abstract base class for all BankMind AI agents.
Provides standardized interface, lifecycle management, logging, and metrics.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field

from bank_ai_suite.core.config.constants import AgentType, TaskStatus
from bank_ai_suite.core.security.audit import AuditLogger


# ─── Schemas ─────────────────────────────────────────────────────────────────

class AgentRequest(BaseModel):
    """Base request schema for all agents."""
    
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    user_id: Optional[str] = None
    parameters: dict[str, Any] = Field(default_factory=dict)
    priority: int = Field(default=3, ge=1, le=5)
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    """Base response schema for all agents."""
    
    request_id: str
    agent_type: str
    status: TaskStatus = TaskStatus.COMPLETED
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    results: dict[str, Any] = Field(default_factory=dict)
    metrics: dict[str, Any] = Field(default_factory=dict)
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    execution_time_ms: float = 0.0
    explainability: dict[str, Any] = Field(default_factory=dict)


class AgentHealth(BaseModel):
    """Agent health status."""
    
    agent_type: str
    status: str = "healthy"
    uptime_seconds: float = 0.0
    tasks_completed: int = 0
    tasks_failed: int = 0
    average_response_ms: float = 0.0
    last_activity: Optional[str] = None
    model_version: Optional[str] = None


RequestT = TypeVar("RequestT", bound=AgentRequest)
ResponseT = TypeVar("ResponseT", bound=AgentResponse)


# ─── Base Agent ──────────────────────────────────────────────────────────────

class BaseAgent(ABC, Generic[RequestT, ResponseT]):
    """
    Abstract base class for all BankMind AI agents.
    
    Every agent must implement:
    - agent_type: The AgentType enum value
    - process(): The core processing logic
    - get_capabilities(): List of agent capabilities
    
    The base class provides:
    - Standardized request/response lifecycle
    - Automatic timing and metrics
    - Audit trail logging
    - Error handling and retry logic
    - Health monitoring
    """
    
    def __init__(self) -> None:
        self._logger = logging.getLogger(f"bankmind.agent.{self.agent_type.value}")
        self._audit = AuditLogger()
        self._start_time = time.time()
        self._tasks_completed: int = 0
        self._tasks_failed: int = 0
        self._total_response_time: float = 0.0
        self._is_initialized: bool = False
    
    @property
    @abstractmethod
    def agent_type(self) -> AgentType:
        """Return the agent type identifier."""
        ...
    
    @abstractmethod
    async def process(self, request: RequestT) -> ResponseT:
        """
        Process an agent request.
        
        This is the core method each agent must implement.
        
        Args:
            request: Typed agent request.
        
        Returns:
            Typed agent response with results.
        """
        ...
    
    @abstractmethod
    def get_capabilities(self) -> list[str]:
        """Return a list of capabilities this agent provides."""
        ...
    
    async def initialize(self) -> None:
        """
        Initialize agent resources (models, connections, etc.).
        Override in subclasses for custom initialization.
        """
        self._is_initialized = True
        self._logger.info(f"Agent {self.agent_type.value} initialized")
    
    async def shutdown(self) -> None:
        """
        Cleanup agent resources.
        Override in subclasses for custom cleanup.
        """
        self._is_initialized = False
        self._logger.info(f"Agent {self.agent_type.value} shut down")
    
    async def execute(self, request: RequestT) -> ResponseT:
        """
        Execute an agent task with full lifecycle management.
        
        Wraps the process() method with:
        - Timing metrics
        - Audit logging
        - Error handling
        - Status tracking
        
        Args:
            request: Agent request.
        
        Returns:
            Agent response with metrics populated.
        """
        start = time.perf_counter()
        
        self._logger.info(
            f"Executing task {request.request_id} | "
            f"Priority: {request.priority}"
        )
        
        try:
            response = await self.process(request)
            
            elapsed = (time.perf_counter() - start) * 1000
            response.execution_time_ms = elapsed
            response.status = TaskStatus.COMPLETED
            
            self._tasks_completed += 1
            self._total_response_time += elapsed
            
            self._audit.log_agent_execution(
                agent_type=self.agent_type.value,
                task_id=request.request_id,
                user_id=request.user_id,
                status="success",
                duration_ms=elapsed,
            )
            
            self._logger.info(
                f"Task {request.request_id} completed in {elapsed:.1f}ms"
            )
            
            return response
            
        except Exception as e:
            elapsed = (time.perf_counter() - start) * 1000
            self._tasks_failed += 1
            
            self._audit.log_agent_execution(
                agent_type=self.agent_type.value,
                task_id=request.request_id,
                user_id=request.user_id,
                status="failure",
                duration_ms=elapsed,
                error=str(e),
            )
            
            self._logger.error(
                f"Task {request.request_id} failed: {e}",
                exc_info=True,
            )
            
            # Return error response
            return AgentResponse(
                request_id=request.request_id,
                agent_type=self.agent_type.value,
                status=TaskStatus.FAILED,
                errors=[str(e)],
                execution_time_ms=elapsed,
            )  # type: ignore
    
    def health_check(self) -> AgentHealth:
        """Get current agent health status."""
        uptime = time.time() - self._start_time
        avg_response = (
            self._total_response_time / self._tasks_completed
            if self._tasks_completed > 0
            else 0.0
        )
        
        return AgentHealth(
            agent_type=self.agent_type.value,
            status="healthy" if self._is_initialized else "not_initialized",
            uptime_seconds=uptime,
            tasks_completed=self._tasks_completed,
            tasks_failed=self._tasks_failed,
            average_response_ms=avg_response,
            last_activity=datetime.now(timezone.utc).isoformat(),
        )
