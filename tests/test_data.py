"""
Tests for Data Infrastructure
"""

import pytest
from bank_ai_suite.data.schemas.synthetic_data import SyntheticDataGenerator
from bank_ai_suite.data.validation.validator import DataValidator, ValidationRule


class TestSyntheticDataGenerator:
    """Test synthetic data generation."""
    
    def test_generate_customers(self):
        gen = SyntheticDataGenerator(seed=42)
        customers = gen.generate_customers(count=50)
        
        assert len(customers) == 50
        for c in customers:
            assert "customer_id" in c
            assert "annual_income" in c
            assert "account_balance" in c
            assert c["age"] >= 18
            assert c["account_balance"] >= 0
    
    def test_generate_transactions(self):
        gen = SyntheticDataGenerator(seed=42)
        transactions = gen.generate_transactions(count=100)
        
        assert len(transactions) == 100
        for t in transactions:
            assert "transaction_id" in t
            assert "amount" in t
            assert t["amount"] >= 0
            assert t["transaction_type"] in ["debit", "credit", "transfer", "withdrawal", "payment"]
    
    def test_generate_loans(self):
        gen = SyntheticDataGenerator(seed=42)
        loans = gen.generate_loan_portfolio(count=30)
        
        assert len(loans) == 30
        for loan in loans:
            assert "loan_id" in loan
            assert "principal" in loan
            assert loan["principal"] > 0
            assert loan["interest_rate"] > 0
    
    def test_generate_financial_statement(self):
        gen = SyntheticDataGenerator(seed=42)
        fs = gen.generate_financial_statement()
        
        assert fs["total_assets"] > 0
        assert fs["total_equity"] > 0
        assert fs["total_assets"] == pytest.approx(
            fs["total_liabilities"] + fs["total_equity"],
            rel=0.01,
        )
    
    def test_reproducible_with_seed(self):
        gen1 = SyntheticDataGenerator(seed=42)
        gen2 = SyntheticDataGenerator(seed=42)
        
        c1 = gen1.generate_customers(10)
        c2 = gen2.generate_customers(10)
        
        for a, b in zip(c1, c2):
            assert a["customer_id"] != b["customer_id"]  # UUIDs differ
            assert a["age"] == b["age"]  # Same seed -> same random values
            assert a["annual_income"] == b["annual_income"]


class TestDataValidator:
    """Test data validation engine."""
    
    def test_not_null_validation(self):
        validator = DataValidator()
        validator.add_rule(ValidationRule(
            rule_id="test_not_null",
            column="name",
            rule_type="not_null",
        ))
        
        data = [
            {"name": "John"},
            {"name": ""},
            {"name": None},
            {"name": "Jane"},
        ]
        
        result = validator.validate(data)
        assert result.total_records == 4
        assert result.failed_records == 2
        assert result.passed_records == 2
    
    def test_range_validation(self):
        validator = DataValidator()
        validator.add_rule(ValidationRule(
            rule_id="test_range",
            column="amount",
            rule_type="range",
            params={"min": 0, "max": 1000000},
        ))
        
        data = [
            {"amount": 500},
            {"amount": -100},
            {"amount": 2000000},
            {"amount": 0},
        ]
        
        result = validator.validate(data)
        assert result.failed_records == 2  # -100 and 2000000
    
    def test_type_validation(self):
        validator = DataValidator()
        validator.add_rule(ValidationRule(
            rule_id="test_type",
            column="value",
            rule_type="type_check",
            params={"type": "float"},
        ))
        
        data = [
            {"value": 42.0},
            {"value": "not_a_number"},
            {"value": 100},
        ]
        
        result = validator.validate(data)
        assert result.failed_records == 1
    
    def test_quality_score(self):
        validator = DataValidator()
        validator.add_rule(ValidationRule(
            rule_id="test_rule",
            column="field",
            rule_type="not_null",
        ))
        
        data = [{"field": "a"}, {"field": "b"}, {"field": None}, {"field": "d"}]
        
        result = validator.validate(data)
        assert result.quality_score == 0.75
    
    def test_banking_rules(self):
        rules = DataValidator.create_banking_rules()
        assert len(rules) >= 4
        
        rule_ids = [r.rule_id for r in rules]
        assert "account_not_null" in rule_ids
        assert "amount_positive" in rule_ids
    
    def test_custom_validator(self):
        validator = DataValidator()
        
        def is_valid_account(value):
            return isinstance(value, str) and value.startswith("ACC-")
        
        validator.register_custom_validator("valid_account", is_valid_account)
        validator.add_rule(ValidationRule(
            rule_id="test_custom",
            column="account",
            rule_type="custom",
            params={"validator": "valid_account"},
        ))
        
        data = [
            {"account": "ACC-001"},
            {"account": "INVALID"},
            {"account": "ACC-002"},
        ]
        
        result = validator.validate(data)
        assert result.failed_records == 1
