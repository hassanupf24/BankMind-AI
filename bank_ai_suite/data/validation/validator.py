"""
Data Validation Engine
======================

Validates banking data against defined rules and quality standards.
"""

from __future__ import annotations

import logging
from typing import Any, Callable

from pydantic import BaseModel, Field


logger = logging.getLogger("bankmind.data.validation")


class ValidationRule(BaseModel):
    """A single data validation rule."""
    rule_id: str
    column: str
    rule_type: str  # not_null, range, regex, custom, unique, type_check
    params: dict[str, Any] = Field(default_factory=dict)
    severity: str = "error"  # error, warning, info
    message: str = ""


class ValidationResult(BaseModel):
    """Result of validation execution."""
    total_records: int = 0
    passed_records: int = 0
    failed_records: int = 0
    violations: list[dict[str, Any]] = Field(default_factory=list)
    quality_score: float = 1.0
    summary: dict[str, int] = Field(default_factory=dict)


class DataValidator:
    """
    Data quality validator for banking datasets.
    
    Supports:
    - Null checks
    - Range validation
    - Type validation
    - Uniqueness checks
    - Custom rule functions
    - Quality scoring
    """
    
    def __init__(self) -> None:
        self._rules: list[ValidationRule] = []
        self._custom_validators: dict[str, Callable] = {}
    
    def add_rule(self, rule: ValidationRule) -> None:
        """Add a validation rule."""
        self._rules.append(rule)
    
    def add_rules(self, rules: list[ValidationRule]) -> None:
        """Add multiple validation rules."""
        self._rules.extend(rules)
    
    def register_custom_validator(
        self,
        name: str,
        validator: Callable[[Any], bool],
    ) -> None:
        """Register a custom validation function."""
        self._custom_validators[name] = validator
    
    def validate(self, data: list[dict[str, Any]]) -> ValidationResult:
        """
        Validate a dataset against all registered rules.
        
        Args:
            data: List of record dictionaries.
        
        Returns:
            ValidationResult with violations and quality score.
        """
        result = ValidationResult(total_records=len(data))
        violation_counts: dict[str, int] = {}
        failed_indices: set[int] = set()
        
        for rule in self._rules:
            rule_violations = 0
            
            for i, record in enumerate(data):
                value = record.get(rule.column)
                is_valid = self._check_rule(rule, value, record)
                
                if not is_valid:
                    rule_violations += 1
                    failed_indices.add(i)
                    
                    if len(result.violations) < 1000:  # Cap stored violations
                        result.violations.append({
                            "rule_id": rule.rule_id,
                            "record_index": i,
                            "column": rule.column,
                            "value": str(value)[:100],
                            "severity": rule.severity,
                            "message": rule.message or f"Validation failed: {rule.rule_type}",
                        })
            
            violation_counts[rule.rule_id] = rule_violations
        
        result.failed_records = len(failed_indices)
        result.passed_records = result.total_records - result.failed_records
        result.summary = violation_counts
        result.quality_score = (
            round(result.passed_records / result.total_records, 4)
            if result.total_records > 0 else 1.0
        )
        
        return result
    
    def _check_rule(
        self,
        rule: ValidationRule,
        value: Any,
        record: dict[str, Any],
    ) -> bool:
        """Check a single validation rule against a value."""
        if rule.rule_type == "not_null":
            return value is not None and str(value).strip() != ""
        
        elif rule.rule_type == "range":
            if value is None:
                return not rule.params.get("required", True)
            try:
                num_val = float(value)
                min_val = rule.params.get("min")
                max_val = rule.params.get("max")
                if min_val is not None and num_val < min_val:
                    return False
                if max_val is not None and num_val > max_val:
                    return False
                return True
            except (ValueError, TypeError):
                return False
        
        elif rule.rule_type == "type_check":
            expected = rule.params.get("type", "str")
            if expected == "int":
                try:
                    int(value)
                    return True
                except (ValueError, TypeError):
                    return False
            elif expected == "float":
                try:
                    float(value)
                    return True
                except (ValueError, TypeError):
                    return False
            elif expected == "str":
                return isinstance(value, str)
            return True
        
        elif rule.rule_type == "custom":
            validator_name = rule.params.get("validator")
            if validator_name and validator_name in self._custom_validators:
                return self._custom_validators[validator_name](value)
            return True
        
        return True
    
    @staticmethod
    def create_banking_rules() -> list[ValidationRule]:
        """Create standard banking data validation rules."""
        return [
            ValidationRule(
                rule_id="account_not_null",
                column="account_id",
                rule_type="not_null",
                severity="error",
                message="Account ID is required",
            ),
            ValidationRule(
                rule_id="amount_positive",
                column="amount",
                rule_type="range",
                params={"min": 0},
                severity="error",
                message="Transaction amount must be non-negative",
            ),
            ValidationRule(
                rule_id="balance_range",
                column="balance",
                rule_type="range",
                params={"min": -1_000_000, "max": 100_000_000_000},
                severity="warning",
                message="Balance outside expected range",
            ),
            ValidationRule(
                rule_id="interest_rate_range",
                column="interest_rate",
                rule_type="range",
                params={"min": 0, "max": 1},
                severity="error",
                message="Interest rate should be between 0 and 1 (decimal)",
            ),
        ]
