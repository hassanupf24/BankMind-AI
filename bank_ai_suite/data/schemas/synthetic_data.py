"""
Banking Data Schemas
====================

Synthetic data generator for testing and development.
Generates realistic banking transaction, customer, and financial data.
"""

from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from pydantic import BaseModel, Field


class SyntheticDataGenerator:
    """
    Generate synthetic banking datasets for testing.
    
    Generates:
    - Customer profiles
    - Transaction records  
    - Loan portfolios
    - Financial statements
    """
    
    FIRST_NAMES = [
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer",
        "Michael", "Linda", "William", "Elizabeth", "David", "Barbara",
        "Ahmed", "Fatima", "Mohammed", "Aisha", "Omar", "Khadija",
    ]
    LAST_NAMES = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
        "Miller", "Davis", "Rodriguez", "Martinez", "Hassan", "Ali",
    ]
    COUNTRIES = ["US", "UK", "DE", "FR", "AE", "SA", "NG", "KE", "IN", "SG"]
    CITIES = ["New York", "London", "Berlin", "Dubai", "Lagos", "Nairobi", "Mumbai", "Singapore"]
    MERCHANT_CATEGORIES = [
        "grocery", "retail", "restaurant", "travel", "utilities",
        "healthcare", "education", "entertainment", "fuel", "online",
    ]
    
    def __init__(self, seed: int = 42) -> None:
        self._rng = random.Random(seed)
    
    def generate_customers(self, count: int = 100) -> list[dict[str, Any]]:
        """Generate synthetic customer profiles."""
        customers = []
        for i in range(count):
            income = self._rng.lognormvariate(10.5, 1.0)
            customers.append({
                "customer_id": f"CUST-{uuid.uuid4().hex[:8].upper()}",
                "first_name": self._rng.choice(self.FIRST_NAMES),
                "last_name": self._rng.choice(self.LAST_NAMES),
                "age": self._rng.randint(18, 80),
                "income_bracket": self._classify_income(income),
                "annual_income": round(income, 2),
                "account_balance": round(self._rng.uniform(100, 500000), 2),
                "num_products": self._rng.randint(1, 8),
                "tenure_months": self._rng.randint(1, 240),
                "transaction_frequency": round(self._rng.uniform(0.5, 50), 1),
                "digital_engagement_score": round(self._rng.uniform(0, 1), 2),
                "satisfaction_score": round(self._rng.uniform(0.3, 1.0), 2),
                "region": self._rng.choice(self.COUNTRIES),
                "employment_status": self._rng.choice([
                    "employed", "self_employed", "retired", "student"
                ]),
                "credit_score": self._rng.randint(350, 850),
            })
        return customers
    
    def generate_transactions(
        self,
        count: int = 1000,
        customer_ids: list[str] | None = None,
        days_back: int = 90,
    ) -> list[dict[str, Any]]:
        """Generate synthetic transaction records."""
        if not customer_ids:
            customer_ids = [f"CUST-{uuid.uuid4().hex[:8].upper()}" for _ in range(50)]
        
        now = datetime.now(timezone.utc)
        transactions = []
        
        for _ in range(count):
            customer_id = self._rng.choice(customer_ids)
            is_fraud = self._rng.random() < 0.02  # 2% fraud rate
            
            if is_fraud:
                amount = self._rng.uniform(5000, 50000)
            else:
                amount = abs(self._rng.gauss(250, 500))
            
            txn_time = now - timedelta(
                days=self._rng.randint(0, days_back),
                hours=self._rng.randint(0, 23),
                minutes=self._rng.randint(0, 59),
            )
            
            transactions.append({
                "transaction_id": f"TXN-{uuid.uuid4().hex[:12].upper()}",
                "account_id": f"ACC-{customer_id[5:]}",
                "customer_id": customer_id,
                "timestamp": txn_time.isoformat(),
                "amount": round(amount, 2),
                "currency": self._rng.choice(["USD", "EUR", "GBP", "AED"]),
                "transaction_type": self._rng.choice([
                    "debit", "credit", "transfer", "withdrawal", "payment"
                ]),
                "merchant_category": self._rng.choice(self.MERCHANT_CATEGORIES),
                "merchant_name": f"Merchant_{self._rng.randint(1, 500)}",
                "location_country": self._rng.choice(self.COUNTRIES),
                "location_city": self._rng.choice(self.CITIES),
                "channel": self._rng.choice(["online", "atm", "pos", "mobile", "branch"]),
                "is_fraud": is_fraud,
            })
        
        return transactions
    
    def generate_loan_portfolio(self, count: int = 200) -> list[dict[str, Any]]:
        """Generate synthetic loan portfolio."""
        loans = []
        for _ in range(count):
            principal = self._rng.uniform(5000, 5000000)
            rate = self._rng.uniform(0.03, 0.25)
            term = self._rng.choice([12, 24, 36, 60, 120, 240, 360])
            is_npl = self._rng.random() < 0.04  # 4% NPL rate
            
            loans.append({
                "loan_id": f"LOAN-{uuid.uuid4().hex[:8].upper()}",
                "customer_id": f"CUST-{uuid.uuid4().hex[:8].upper()}",
                "principal": round(principal, 2),
                "interest_rate": round(rate, 4),
                "term_months": term,
                "remaining_balance": round(principal * self._rng.uniform(0.1, 1.0), 2),
                "monthly_payment": round(
                    principal * (rate / 12) / (1 - (1 + rate / 12) ** -term), 2
                ),
                "loan_type": self._rng.choice([
                    "mortgage", "personal", "auto", "business", "credit_line"
                ]),
                "collateral_value": round(principal * self._rng.uniform(0.8, 2.0), 2),
                "days_past_due": self._rng.randint(0, 180) if is_npl else 0,
                "is_npl": is_npl,
                "risk_grade": self._rng.choice(["A", "B", "C", "D", "E"]),
                "origination_date": (
                    datetime.now(timezone.utc) - timedelta(days=self._rng.randint(30, 1800))
                ).isoformat(),
            })
        
        return loans
    
    def generate_financial_statement(self) -> dict[str, float]:
        """Generate synthetic bank financial statement data."""
        total_assets = self._rng.uniform(1e9, 50e9)
        equity_ratio = self._rng.uniform(0.08, 0.15)
        
        return {
            "total_assets": round(total_assets, 2),
            "total_liabilities": round(total_assets * (1 - equity_ratio), 2),
            "total_equity": round(total_assets * equity_ratio, 2),
            "net_income": round(total_assets * self._rng.uniform(0.005, 0.025), 2),
            "revenue": round(total_assets * self._rng.uniform(0.03, 0.08), 2),
            "operating_expenses": round(total_assets * self._rng.uniform(0.015, 0.04), 2),
            "interest_income": round(total_assets * self._rng.uniform(0.02, 0.06), 2),
            "interest_expense": round(total_assets * self._rng.uniform(0.008, 0.025), 2),
            "provision_for_losses": round(total_assets * self._rng.uniform(0.002, 0.01), 2),
            "non_performing_loans": round(total_assets * 0.6 * self._rng.uniform(0.02, 0.08), 2),
            "total_loans": round(total_assets * self._rng.uniform(0.5, 0.75), 2),
            "total_deposits": round(total_assets * self._rng.uniform(0.6, 0.85), 2),
            "tier1_capital": round(total_assets * equity_ratio * self._rng.uniform(0.7, 0.9), 2),
            "tier2_capital": round(total_assets * equity_ratio * self._rng.uniform(0.1, 0.3), 2),
            "risk_weighted_assets": round(total_assets * self._rng.uniform(0.6, 0.85), 2),
            "liquid_assets": round(total_assets * self._rng.uniform(0.15, 0.35), 2),
            "net_cash_outflows": round(total_assets * self._rng.uniform(0.05, 0.2), 2),
        }
    
    def _classify_income(self, income: float) -> str:
        """Classify income into brackets."""
        if income < 30000:
            return "low"
        elif income < 75000:
            return "medium"
        elif income < 150000:
            return "high"
        else:
            return "ultra_high"
