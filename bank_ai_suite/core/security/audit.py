"""
Audit Trail Logger
==================

Comprehensive audit logging for all system operations.
Provides immutable, timestamped records for regulatory compliance.
"""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field


logger = logging.getLogger("bankmind.audit")


class AuditEntry(BaseModel):
    """Structured audit log entry."""
    
    audit_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    user_id: Optional[str] = None
    user_role: Optional[str] = None
    action: str = Field(..., description="Action performed")
    resource_type: str = Field(..., description="Type of resource accessed")
    resource_id: Optional[str] = None
    agent_type: Optional[str] = None
    request_data: Optional[dict[str, Any]] = None
    response_summary: Optional[str] = None
    status: str = Field(default="success", description="success, failure, error")
    ip_address: Optional[str] = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    
    def to_log_line(self) -> str:
        """Convert to a structured log line."""
        return json.dumps(self.model_dump(), default=str, separators=(",", ":"))


class AuditLogger:
    """
    Audit trail logger for compliance and governance.
    
    Logs all agent executions, data access, model operations,
    authentication events, and configuration changes.
    
    In production, integrates with a persistent audit store (PostgreSQL/Elasticsearch).
    """
    
    def __init__(self) -> None:
        self._logger = logging.getLogger("bankmind.audit")
        self._entries: list[AuditEntry] = []
    
    def log(
        self,
        action: str,
        resource_type: str,
        resource_id: str | None = None,
        user_id: str | None = None,
        user_role: str | None = None,
        agent_type: str | None = None,
        request_data: dict[str, Any] | None = None,
        response_summary: str | None = None,
        status: str = "success",
        ip_address: str | None = None,
        **metadata: Any,
    ) -> AuditEntry:
        """
        Create and persist an audit log entry.
        
        Args:
            action: Description of the action (e.g., "model_training", "data_export").
            resource_type: Type of resource (e.g., "agent", "model", "report").
            resource_id: Identifier of the specific resource.
            user_id: ID of the user performing the action.
            user_role: Role of the user.
            agent_type: Agent involved in the action.
            request_data: Input data (sanitized).
            response_summary: Summary of the response/result.
            status: Outcome status.
            ip_address: Client IP address.
            **metadata: Additional key-value metadata.
        
        Returns:
            Created AuditEntry.
        """
        entry = AuditEntry(
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            user_id=user_id,
            user_role=user_role,
            agent_type=agent_type,
            request_data=request_data,
            response_summary=response_summary,
            status=status,
            ip_address=ip_address,
            metadata=metadata,
        )
        
        self._entries.append(entry)
        self._logger.info(entry.to_log_line())
        
        return entry
    
    def log_agent_execution(
        self,
        agent_type: str,
        task_id: str,
        user_id: str | None = None,
        status: str = "success",
        duration_ms: float | None = None,
        **metadata: Any,
    ) -> AuditEntry:
        """Log an agent execution event."""
        return self.log(
            action="agent_execution",
            resource_type="agent",
            resource_id=task_id,
            user_id=user_id,
            agent_type=agent_type,
            status=status,
            duration_ms=duration_ms,
            **metadata,
        )
    
    def log_data_access(
        self,
        user_id: str,
        table_name: str,
        operation: str,
        row_count: int | None = None,
        **metadata: Any,
    ) -> AuditEntry:
        """Log a data access event."""
        return self.log(
            action=f"data_{operation}",
            resource_type="database",
            resource_id=table_name,
            user_id=user_id,
            row_count=row_count,
            **metadata,
        )
    
    def log_authentication(
        self,
        user_id: str,
        event_type: str,
        success: bool,
        ip_address: str | None = None,
        **metadata: Any,
    ) -> AuditEntry:
        """Log an authentication event."""
        return self.log(
            action=f"auth_{event_type}",
            resource_type="authentication",
            user_id=user_id,
            status="success" if success else "failure",
            ip_address=ip_address,
            **metadata,
        )
    
    def get_entries(
        self,
        user_id: str | None = None,
        action: str | None = None,
        limit: int = 100,
    ) -> list[AuditEntry]:
        """Retrieve audit entries with optional filtering."""
        entries = self._entries
        
        if user_id:
            entries = [e for e in entries if e.user_id == user_id]
        if action:
            entries = [e for e in entries if e.action == action]
        
        return entries[-limit:]
    
    def export_entries(self, format: str = "json") -> str:
        """Export all audit entries as JSON."""
        return json.dumps(
            [e.model_dump() for e in self._entries],
            default=str,
            indent=2,
        )
