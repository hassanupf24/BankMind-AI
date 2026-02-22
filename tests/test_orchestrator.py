"""
Tests for Multi-Agent Orchestrator
"""

import pytest
import asyncio

from bank_ai_suite.core.orchestrator.engine import (
    OrchestrationEngine, Workflow, WorkflowStep,
)
from bank_ai_suite.core.config.constants import AgentType, TaskPriority, TaskStatus
from bank_ai_suite.agents.base_agent import AgentRequest
from bank_ai_suite.agents.risk_agent.schemas import RiskRequest, CreditScoreInput


class TestOrchestrator:
    """Test orchestration engine."""
    
    @pytest.mark.asyncio
    async def test_register_agents(self, orchestrator):
        agents = orchestrator.list_agents()
        assert len(agents) == 6
    
    @pytest.mark.asyncio
    async def test_submit_task(self, orchestrator):
        await orchestrator.initialize_all()
        
        request = RiskRequest(
            analysis_type="credit_scoring",
            credit_input=CreditScoreInput(
                customer_id="CUST-TEST",
                annual_income=75000,
                debt_to_income_ratio=0.3,
                credit_history_years=10,
                num_open_accounts=3,
                num_delinquencies=0,
                total_credit_limit=40000,
                current_balance=12000,
                employment_status="employed",
            ),
        )
        
        task = await orchestrator.submit_task(
            agent_type=AgentType.RISK,
            request=request,
            priority=TaskPriority.HIGH,
            user_id="test_user",
        )
        
        assert task.status == TaskStatus.COMPLETED
        assert task.response_data is not None
        assert task.execution_time_ms > 0
        
        await orchestrator.shutdown_all()
    
    @pytest.mark.asyncio
    async def test_invalid_agent(self, orchestrator):
        request = AgentRequest()
        
        with pytest.raises(ValueError, match="Agent not registered"):
            # Try submitting to a non-existent agent type
            # We'll simulate by removing an agent
            agent_type = AgentType.RISK
            orchestrator._agents.pop(agent_type, None)
            await orchestrator.submit_task(
                agent_type=agent_type,
                request=request,
            )
    
    @pytest.mark.asyncio
    async def test_metrics(self, orchestrator):
        metrics = orchestrator.get_metrics()
        
        assert "total_tasks" in metrics
        assert "completed" in metrics
        assert "failed" in metrics
        assert "registered_agents" in metrics
        assert metrics["registered_agents"] == 6
    
    @pytest.mark.asyncio
    async def test_workflow_execution(self, orchestrator):
        await orchestrator.initialize_all()
        
        workflow = Workflow(
            name="Risk Assessment Workflow",
            steps=[
                WorkflowStep(
                    step_id="step1",
                    agent_type=AgentType.RISK,
                    request={
                        "analysis_type": "credit_scoring",
                        "credit_input": {
                            "customer_id": "CUST-WF-001",
                            "annual_income": 90000,
                            "debt_to_income_ratio": 0.25,
                            "credit_history_years": 15,
                            "num_open_accounts": 5,
                            "num_delinquencies": 0,
                            "total_credit_limit": 60000,
                            "current_balance": 10000,
                            "employment_status": "employed",
                        },
                    },
                ),
            ],
        )
        
        result = await orchestrator.execute_workflow(workflow, user_id="test_user")
        
        assert result.status == TaskStatus.COMPLETED
        assert result.total_execution_time_ms > 0
        assert len(result.errors) == 0
        
        await orchestrator.shutdown_all()


class TestMessageBus:
    """Test inter-agent messaging."""
    
    @pytest.mark.asyncio
    async def test_publish_subscribe(self):
        from bank_ai_suite.core.messaging.message_bus import MessageBus, Message, MessageType
        
        bus = MessageBus()
        received_messages: list[Message] = []
        
        async def handler(msg: Message):
            received_messages.append(msg)
        
        await bus.subscribe("test.topic", handler)
        
        msg = Message(
            message_type=MessageType.EVENT,
            source_agent="test_agent",
            topic="test.topic",
            payload={"data": "test"},
        )
        
        await bus.publish(msg)
        
        assert len(received_messages) == 1
        assert received_messages[0].payload["data"] == "test"
    
    @pytest.mark.asyncio
    async def test_broadcast(self):
        from bank_ai_suite.core.messaging.message_bus import MessageBus
        
        bus = MessageBus()
        count = 0
        
        async def handler1(msg):
            nonlocal count
            count += 1
        
        async def handler2(msg):
            nonlocal count
            count += 1
        
        await bus.subscribe("broadcast.topic", handler1)
        await bus.subscribe("broadcast.topic", handler2)
        
        await bus.broadcast(
            source="test",
            topic="broadcast.topic",
            payload={"event": "test"},
        )
        
        assert count == 2
    
    @pytest.mark.asyncio
    async def test_message_history(self):
        from bank_ai_suite.core.messaging.message_bus import MessageBus, Message, MessageType
        
        bus = MessageBus()
        
        for i in range(5):
            msg = Message(
                message_type=MessageType.EVENT,
                source_agent=f"agent_{i}",
                topic="history.test",
                payload={"index": i},
            )
            await bus.publish(msg)
        
        history = bus.get_history(topic="history.test")
        assert len(history) == 5
