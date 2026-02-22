"""
Inter-Agent Message Bus
=======================

Event-driven message bus for agent communication.
Supports pub/sub patterns, request/reply, and broadcast messaging.
"""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Awaitable, Optional

from pydantic import BaseModel, Field


logger = logging.getLogger("bankmind.messaging")


class MessageType(str, Enum):
    """Types of messages in the system."""
    TASK_REQUEST = "task_request"
    TASK_RESPONSE = "task_response"
    EVENT = "event"
    COMMAND = "command"
    QUERY = "query"
    NOTIFICATION = "notification"
    HEARTBEAT = "heartbeat"
    ERROR = "error"


class Message(BaseModel):
    """Structured inter-agent message."""
    
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    message_type: MessageType
    source_agent: str
    target_agent: Optional[str] = None  # None = broadcast
    topic: str
    payload: dict[str, Any] = Field(default_factory=dict)
    correlation_id: Optional[str] = None
    priority: int = Field(default=3, ge=1, le=5)
    ttl_seconds: Optional[int] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    
    def create_reply(
        self,
        payload: dict[str, Any],
        message_type: MessageType = MessageType.TASK_RESPONSE,
    ) -> Message:
        """Create a reply message correlated to this message."""
        return Message(
            message_type=message_type,
            source_agent=self.target_agent or "system",
            target_agent=self.source_agent,
            topic=f"{self.topic}.reply",
            payload=payload,
            correlation_id=self.message_id,
            priority=self.priority,
        )


# Type alias for message handlers
MessageHandler = Callable[[Message], Awaitable[None]]


class MessageBus:
    """
    In-memory async message bus for inter-agent communication.
    
    Supports:
    - Topic-based publish/subscribe
    - Direct agent-to-agent messaging
    - Request/reply patterns with correlation IDs
    - Message priority ordering
    - Event broadcasting
    
    In production: Replace with Redis Pub/Sub or RabbitMQ.
    """
    
    def __init__(self) -> None:
        self._subscribers: dict[str, list[MessageHandler]] = {}
        self._agent_handlers: dict[str, MessageHandler] = {}
        self._message_history: list[Message] = []
        self._max_history: int = 10_000
        self._lock = asyncio.Lock()
    
    async def subscribe(self, topic: str, handler: MessageHandler) -> None:
        """
        Subscribe a handler to a topic.
        
        Args:
            topic: Topic pattern to subscribe to.
            handler: Async callback for received messages.
        """
        async with self._lock:
            if topic not in self._subscribers:
                self._subscribers[topic] = []
            self._subscribers[topic].append(handler)
            logger.debug(f"Subscribed handler to topic: {topic}")
    
    async def unsubscribe(self, topic: str, handler: MessageHandler) -> None:
        """Unsubscribe a handler from a topic."""
        async with self._lock:
            if topic in self._subscribers:
                self._subscribers[topic] = [
                    h for h in self._subscribers[topic] if h != handler
                ]
    
    def register_agent(self, agent_id: str, handler: MessageHandler) -> None:
        """Register a direct message handler for an agent."""
        self._agent_handlers[agent_id] = handler
        logger.info(f"Registered agent handler: {agent_id}")
    
    async def publish(self, message: Message) -> None:
        """
        Publish a message to topic subscribers and direct targets.
        
        Args:
            message: Message to publish.
        """
        # Store in history
        self._message_history.append(message)
        if len(self._message_history) > self._max_history:
            self._message_history = self._message_history[-self._max_history:]
        
        logger.debug(
            f"Publishing message: {message.message_type.value} "
            f"from {message.source_agent} topic={message.topic}"
        )
        
        tasks: list[asyncio.Task] = []
        
        # Deliver to topic subscribers
        handlers = self._subscribers.get(message.topic, [])
        for handler in handlers:
            tasks.append(asyncio.create_task(self._safe_deliver(handler, message)))
        
        # Deliver to direct target agent
        if message.target_agent and message.target_agent in self._agent_handlers:
            handler = self._agent_handlers[message.target_agent]
            tasks.append(asyncio.create_task(self._safe_deliver(handler, message)))
        
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    
    async def request(
        self,
        message: Message,
        timeout: float = 30.0,
    ) -> Message | None:
        """
        Send a request and wait for a correlated reply.
        
        Args:
            message: Request message.
            timeout: Seconds to wait for reply.
        
        Returns:
            Reply message or None on timeout.
        """
        reply_event = asyncio.Event()
        reply_holder: list[Message] = []
        
        async def reply_handler(msg: Message) -> None:
            if msg.correlation_id == message.message_id:
                reply_holder.append(msg)
                reply_event.set()
        
        reply_topic = f"{message.topic}.reply"
        await self.subscribe(reply_topic, reply_handler)
        
        try:
            await self.publish(message)
            
            try:
                await asyncio.wait_for(reply_event.wait(), timeout=timeout)
            except asyncio.TimeoutError:
                logger.warning(f"Request timeout for message {message.message_id}")
                return None
            
            return reply_holder[0] if reply_holder else None
        finally:
            await self.unsubscribe(reply_topic, reply_handler)
    
    async def broadcast(
        self,
        source: str,
        topic: str,
        payload: dict[str, Any],
        priority: int = 3,
    ) -> None:
        """Broadcast a message to all subscribers of a topic."""
        message = Message(
            message_type=MessageType.EVENT,
            source_agent=source,
            topic=topic,
            payload=payload,
            priority=priority,
        )
        await self.publish(message)
    
    async def _safe_deliver(self, handler: MessageHandler, message: Message) -> None:
        """Safely deliver a message to a handler, catching exceptions."""
        try:
            await handler(message)
        except Exception as e:
            logger.error(
                f"Error delivering message {message.message_id} "
                f"to handler: {e}"
            )
    
    def get_history(
        self,
        topic: str | None = None,
        source_agent: str | None = None,
        limit: int = 100,
    ) -> list[Message]:
        """Get message history with optional filtering."""
        msgs = self._message_history
        if topic:
            msgs = [m for m in msgs if m.topic == topic]
        if source_agent:
            msgs = [m for m in msgs if m.source_agent == source_agent]
        return msgs[-limit:]
