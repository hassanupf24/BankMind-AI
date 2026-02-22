"""Messaging module - inter-agent communication and event bus."""
from .message_bus import MessageBus, Message, MessageType

__all__ = ["MessageBus", "Message", "MessageType"]
