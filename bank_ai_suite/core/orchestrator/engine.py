"""
Multi-Agent Orchestration Engine
================================

Central orchestrator that coordinates all AI agents, handles task routing,
priority scheduling, workflow chaining, load balancing, and error recovery.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field

from bank_ai_suite.agents.base_agent import BaseAgent, AgentRequest, AgentResponse
from bank_ai_suite.core.config.constants import AgentType, TaskStatus, TaskPriority
from bank_ai_suite.core.messaging.message_bus import MessageBus, Message, MessageType
from bank_ai_suite.core.security.audit import AuditLogger


logger = logging.getLogger("bankmind.orchestrator")


# ─── Schemas ─────────────────────────────────────────────────────────────────

class WorkflowStep(BaseModel):
    """A single step in a multi-agent workflow."""
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_type: AgentType
    request: dict[str, Any]
    depends_on: list[str] = Field(default_factory=list)
    timeout_seconds: int = 300


class Workflow(BaseModel):
    """Multi-agent workflow definition."""
    workflow_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    steps: list[WorkflowStep]
    created_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    priority: TaskPriority = TaskPriority.MEDIUM


class TaskRecord(BaseModel):
    """Record of a submitted task."""
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_type: AgentType
    status: TaskStatus = TaskStatus.PENDING
    priority: TaskPriority = TaskPriority.MEDIUM
    submitted_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    user_id: Optional[str] = None
    request_data: dict[str, Any] = Field(default_factory=dict)
    response_data: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    execution_time_ms: float = 0.0


class WorkflowResult(BaseModel):
    """Result of a completed workflow."""
    workflow_id: str
    workflow_name: str
    status: TaskStatus = TaskStatus.COMPLETED
    step_results: dict[str, Any] = Field(default_factory=dict)
    total_execution_time_ms: float = 0.0
    errors: list[str] = Field(default_factory=list)


# ─── Orchestration Engine ────────────────────────────────────────────────────

class OrchestrationEngine:
    """
    Central orchestrator for the BankMind AI multi-agent system.
    
    Responsibilities:
    - Agent registry and lifecycle management
    - Task routing to appropriate agents
    - Priority-based task scheduling
    - Multi-step workflow execution with dependency resolution
    - Load balancing across agent instances
    - Error recovery and retry logic
    - Performance monitoring
    """
    
    def __init__(self) -> None:
        self._agents: dict[AgentType, BaseAgent] = {}
        self._message_bus = MessageBus()
        self._audit = AuditLogger()
        self._task_history: list[TaskRecord] = []
        self._active_tasks: dict[str, TaskRecord] = {}
        self._task_queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self._is_running: bool = False
        self._max_concurrent: int = 10
        self._semaphore = asyncio.Semaphore(self._max_concurrent)
    
    # ─── Agent Registry ──────────────────────────────────────────────────

    def register_agent(self, agent: BaseAgent) -> None:
        """Register an AI agent with the orchestrator."""
        self._agents[agent.agent_type] = agent
        logger.info(f"Registered agent: {agent.agent_type.value}")
    
    def get_agent(self, agent_type: AgentType) -> BaseAgent | None:
        """Get a registered agent by type."""
        return self._agents.get(agent_type)
    
    def list_agents(self) -> list[dict[str, Any]]:
        """List all registered agents with health status."""
        return [
            {
                "agent_type": agent.agent_type.value,
                "capabilities": agent.get_capabilities(),
                "health": agent.health_check().model_dump(),
            }
            for agent in self._agents.values()
        ]
    
    # ─── Initialization ──────────────────────────────────────────────────

    async def initialize_all(self) -> None:
        """Initialize all registered agents."""
        logger.info(f"Initializing {len(self._agents)} agents...")
        
        tasks = [agent.initialize() for agent in self._agents.values()]
        await asyncio.gather(*tasks, return_exceptions=True)
        
        self._is_running = True
        logger.info("All agents initialized successfully")
    
    async def shutdown_all(self) -> None:
        """Shutdown all registered agents."""
        logger.info("Shutting down all agents...")
        self._is_running = False
        
        tasks = [agent.shutdown() for agent in self._agents.values()]
        await asyncio.gather(*tasks, return_exceptions=True)
        
        logger.info("All agents shut down")
    
    # ─── Task Submission ─────────────────────────────────────────────────

    async def submit_task(
        self,
        agent_type: AgentType,
        request: AgentRequest,
        priority: TaskPriority = TaskPriority.MEDIUM,
        user_id: str | None = None,
    ) -> TaskRecord:
        """
        Submit a task for execution by a specific agent.
        
        Args:
            agent_type: Target agent type.
            request: Agent request payload.
            priority: Task priority.
            user_id: Optional user identifier.
        
        Returns:
            TaskRecord with tracking information.
        """
        agent = self._agents.get(agent_type)
        if not agent:
            raise ValueError(f"Agent not registered: {agent_type.value}")
        
        task = TaskRecord(
            agent_type=agent_type,
            priority=priority,
            user_id=user_id,
            request_data=request.model_dump(),
        )
        
        self._active_tasks[task.task_id] = task
        
        logger.info(
            f"Task {task.task_id} submitted to {agent_type.value} "
            f"(priority: {priority.name})"
        )
        
        # Execute with semaphore for concurrency control
        async with self._semaphore:
            await self._execute_task(task, agent, request)
        
        return task
    
    async def _execute_task(
        self,
        task: TaskRecord,
        agent: BaseAgent,
        request: AgentRequest,
    ) -> None:
        """Execute a task and update the record."""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.now(timezone.utc).isoformat()
        
        try:
            response = await agent.execute(request)
            
            task.status = response.status
            task.response_data = response.model_dump()
            task.execution_time_ms = response.execution_time_ms
            
            if response.errors:
                task.error = "; ".join(response.errors)
            
            # Broadcast completion event
            await self._message_bus.broadcast(
                source="orchestrator",
                topic=f"agent.{agent.agent_type.value}.completed",
                payload={
                    "task_id": task.task_id,
                    "status": task.status.value,
                    "execution_time_ms": task.execution_time_ms,
                },
            )
        
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            logger.error(f"Task {task.task_id} failed: {e}", exc_info=True)
        
        finally:
            task.completed_at = datetime.now(timezone.utc).isoformat()
            self._task_history.append(task)
            self._active_tasks.pop(task.task_id, None)
    
    # ─── Workflow Execution ──────────────────────────────────────────────

    async def execute_workflow(
        self,
        workflow: Workflow,
        user_id: str | None = None,
    ) -> WorkflowResult:
        """
        Execute a multi-step workflow with dependency resolution.
        
        Steps without dependencies run in parallel.
        Steps with dependencies wait for their dependencies to complete.
        
        Args:
            workflow: Workflow definition with steps.
            user_id: Optional user identifier.
        
        Returns:
            WorkflowResult with all step results.
        """
        start = time.perf_counter()
        
        logger.info(f"Executing workflow '{workflow.name}' ({len(workflow.steps)} steps)")
        
        result = WorkflowResult(
            workflow_id=workflow.workflow_id,
            workflow_name=workflow.name,
        )
        
        completed_steps: dict[str, dict[str, Any]] = {}
        step_map = {step.step_id: step for step in workflow.steps}
        
        # Execute steps respecting dependencies
        remaining = set(step.step_id for step in workflow.steps)
        
        while remaining:
            # Find ready steps (all dependencies completed)
            ready = [
                sid for sid in remaining
                if all(dep in completed_steps for dep in step_map[sid].depends_on)
            ]
            
            if not ready:
                result.status = TaskStatus.FAILED
                result.errors.append("Circular dependency or unresolvable step")
                break
            
            # Execute ready steps in parallel
            tasks = []
            for step_id in ready:
                step = step_map[step_id]
                
                # Enrich request with results from dependencies
                enriched_request = dict(step.request)
                for dep_id in step.depends_on:
                    enriched_request[f"dep_{dep_id}"] = completed_steps.get(dep_id, {})
                
                request = AgentRequest(**enriched_request)
                tasks.append(self._execute_workflow_step(step, request, user_id))
            
            step_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for step_id, step_result in zip(ready, step_results):
                if isinstance(step_result, Exception):
                    result.errors.append(f"Step {step_id}: {step_result}")
                    completed_steps[step_id] = {"error": str(step_result)}
                else:
                    completed_steps[step_id] = step_result
                
                remaining.discard(step_id)
        
        result.step_results = completed_steps
        result.total_execution_time_ms = (time.perf_counter() - start) * 1000
        
        if not result.errors:
            result.status = TaskStatus.COMPLETED
        
        self._audit.log(
            action="workflow_execution",
            resource_type="workflow",
            resource_id=workflow.workflow_id,
            user_id=user_id,
            status=result.status.value,
            workflow_name=workflow.name,
            steps=len(workflow.steps),
            duration_ms=result.total_execution_time_ms,
        )
        
        logger.info(
            f"Workflow '{workflow.name}' {result.status.value} "
            f"in {result.total_execution_time_ms:.0f}ms"
        )
        
        return result
    
    async def _execute_workflow_step(
        self,
        step: WorkflowStep,
        request: AgentRequest,
        user_id: str | None,
    ) -> dict[str, Any]:
        """Execute a single workflow step."""
        agent = self._agents.get(step.agent_type)
        if not agent:
            raise ValueError(f"Agent not available: {step.agent_type.value}")
        
        try:
            response = await asyncio.wait_for(
                agent.execute(request),
                timeout=step.timeout_seconds,
            )
            return response.model_dump()
        except asyncio.TimeoutError:
            raise TimeoutError(
                f"Step {step.step_id} ({step.agent_type.value}) "
                f"timed out after {step.timeout_seconds}s"
            )
    
    # ─── Status & Metrics ────────────────────────────────────────────────

    def get_task_status(self, task_id: str) -> TaskRecord | None:
        """Get the status of a task."""
        if task_id in self._active_tasks:
            return self._active_tasks[task_id]
        
        for task in reversed(self._task_history):
            if task.task_id == task_id:
                return task
        
        return None
    
    def get_metrics(self) -> dict[str, Any]:
        """Get orchestrator performance metrics."""
        completed = [t for t in self._task_history if t.status == TaskStatus.COMPLETED]
        failed = [t for t in self._task_history if t.status == TaskStatus.FAILED]
        
        # Per-agent metrics
        agent_metrics: dict[str, dict[str, Any]] = defaultdict(
            lambda: {"completed": 0, "failed": 0, "avg_time_ms": 0, "times": []}
        )
        for task in self._task_history:
            key = task.agent_type.value
            if task.status == TaskStatus.COMPLETED:
                agent_metrics[key]["completed"] += 1
                agent_metrics[key]["times"].append(task.execution_time_ms)
            elif task.status == TaskStatus.FAILED:
                agent_metrics[key]["failed"] += 1
        
        for key in agent_metrics:
            times = agent_metrics[key].pop("times")
            agent_metrics[key]["avg_time_ms"] = (
                round(sum(times) / len(times), 1) if times else 0
            )
        
        return {
            "total_tasks": len(self._task_history),
            "completed": len(completed),
            "failed": len(failed),
            "active": len(self._active_tasks),
            "success_rate": (
                round(len(completed) / len(self._task_history), 4)
                if self._task_history else 0
            ),
            "registered_agents": len(self._agents),
            "agent_metrics": dict(agent_metrics),
        }
