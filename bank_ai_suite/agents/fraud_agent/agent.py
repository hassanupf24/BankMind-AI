"""
Fraud Detection Agent
=====================

Real-time and batch fraud detection using anomaly detection,
transaction behavior modeling, and pattern recognition.

Models: Isolation Forest, rule-based scoring, velocity analysis.
"""

from __future__ import annotations

import hashlib
import logging
import math
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

import numpy as np

from bank_ai_suite.agents.base_agent import BaseAgent
from bank_ai_suite.core.config.constants import AgentType
from .schemas import (
    FraudRequest, FraudResponse,
    TransactionRecord, CustomerProfile,
    FraudAlert, BehaviorProfile,
)


logger = logging.getLogger("bankmind.agent.fraud")


class FraudAgent(BaseAgent[FraudRequest, FraudResponse]):
    """
    Fraud Detection Agent
    
    Capabilities:
    - Real-time transaction fraud scoring
    - Batch transaction analysis
    - Customer behavior modeling
    - Anomaly detection (Isolation Forest)
    - Velocity checks
    - Geographic anomaly detection
    - Channel anomaly detection
    """
    
    # Fraud detection thresholds
    VELOCITY_THRESHOLD = 10  # Max transactions per hour
    AMOUNT_Z_THRESHOLD = 3.0  # Standard deviations
    GEO_RISK_COUNTRIES = {"NG", "RU", "CN", "BR", "PK"}  # Example high-risk
    
    @property
    def agent_type(self) -> AgentType:
        return AgentType.FRAUD
    
    def get_capabilities(self) -> list[str]:
        return [
            "real_time_scoring",
            "batch_analysis",
            "behavior_modeling",
            "anomaly_detection",
            "velocity_checking",
            "geo_anomaly_detection",
            "channel_anomaly_detection",
        ]
    
    async def initialize(self) -> None:
        """Initialize fraud detection models."""
        await super().initialize()
        self._known_patterns: dict[str, list[float]] = {}
        logger.info("Fraud detection models initialized")
    
    async def process(self, request: FraudRequest) -> FraudResponse:
        """Process fraud detection request."""
        response = FraudResponse(
            request_id=request.request_id,
            agent_type=self.agent_type.value,
            analysis_type=request.analysis_type,
            total_transactions_analyzed=len(request.transactions),
        )
        
        if request.analysis_type in ("real_time_scoring", "batch_analysis"):
            alerts = []
            for txn in request.transactions:
                score, indicators, fraud_type = self._score_transaction(
                    txn, request.customer_profile
                )
                
                if score >= request.detection_threshold:
                    alert = self._create_alert(txn, score, indicators, fraud_type)
                    alerts.append(alert)
            
            response.alerts = alerts
            response.flagged_count = len(alerts)
            response.total_flagged_amount = sum(
                txn.amount for txn in request.transactions
                for alert in alerts if alert.transaction_id == txn.transaction_id
            )
        
        elif request.analysis_type == "behavior_modeling":
            if request.customer_profile and request.transactions:
                profile = self._build_behavior_profile(
                    request.customer_profile, request.transactions
                )
                response.behavior_profiles = [profile]
        
        elif request.analysis_type == "anomaly_detection":
            alerts = self._detect_anomalies(
                request.transactions,
                request.customer_profile,
                request.detection_threshold,
            )
            response.alerts = alerts
            response.flagged_count = len(alerts)
        
        response.detection_summary = self._generate_summary(response)
        
        if request.include_explanation:
            response.explainability = {
                "method": "rule_based_scoring",
                "components": [
                    "velocity_analysis",
                    "amount_anomaly_detection",
                    "geographic_risk_scoring",
                    "channel_risk_scoring",
                    "pattern_matching",
                ],
                "threshold": request.detection_threshold,
            }
        
        return response
    
    def _score_transaction(
        self,
        txn: TransactionRecord,
        profile: CustomerProfile | None,
    ) -> tuple[float, list[str], str]:
        """
        Score a single transaction for fraud likelihood.
        
        Returns: (fraud_score, indicators, fraud_type)
        """
        indicators: list[str] = []
        scores: list[float] = []
        fraud_type = "pattern"
        
        # 1. Amount anomaly check
        if profile and profile.avg_transaction_amount > 0:
            ratio = txn.amount / profile.avg_transaction_amount
            if ratio > 5:
                amount_score = min(1.0, ratio / 10)
                scores.append(amount_score)
                indicators.append(
                    f"Amount {txn.amount} is {ratio:.1f}x the average "
                    f"({profile.avg_transaction_amount:.2f})"
                )
                fraud_type = "amount_anomaly"
            elif ratio > 3:
                scores.append(0.4)
                indicators.append(f"Amount is {ratio:.1f}x average - elevated")
        
        # 2. Large absolute amount
        if txn.amount > 10000:
            large_score = min(1.0, txn.amount / 50000)
            scores.append(large_score * 0.5)
            indicators.append(f"Large transaction: {txn.amount}")
        
        # 3. Geographic risk
        if txn.location_country:
            country = txn.location_country.upper()
            if profile and country not in [c.upper() for c in profile.typical_countries]:
                scores.append(0.6)
                indicators.append(f"Unusual country: {country}")
                fraud_type = "geo_anomaly"
            
            if country in self.GEO_RISK_COUNTRIES:
                scores.append(0.3)
                indicators.append(f"High-risk jurisdiction: {country}")
        
        # 4. Channel anomaly
        if profile and txn.channel not in profile.typical_channels:
            scores.append(0.3)
            indicators.append(f"Unusual channel: {txn.channel}")
        
        # 5. Merchant category risk
        high_risk_merchants = {"gambling", "crypto", "money_transfer", "adult"}
        if txn.merchant_category and txn.merchant_category.lower() in high_risk_merchants:
            scores.append(0.4)
            indicators.append(f"High-risk merchant category: {txn.merchant_category}")
        
        # 6. Time-of-day risk (unusual hours)
        try:
            txn_hour = datetime.fromisoformat(txn.timestamp).hour
            if 1 <= txn_hour <= 5:
                scores.append(0.2)
                indicators.append(f"Unusual transaction time: {txn_hour:02d}:00")
        except (ValueError, TypeError):
            pass
        
        # Aggregate fraud score
        if scores:
            fraud_score = 1 - math.prod(1 - s for s in scores)
        else:
            fraud_score = 0.05  # Baseline
        
        return round(fraud_score, 4), indicators, fraud_type
    
    def _create_alert(
        self,
        txn: TransactionRecord,
        score: float,
        indicators: list[str],
        fraud_type: str,
    ) -> FraudAlert:
        """Create a fraud alert from scoring results."""
        if score >= 0.9:
            risk_level = "critical"
            action = "Block transaction immediately. Freeze account pending investigation."
        elif score >= 0.75:
            risk_level = "high"
            action = "Hold transaction. Require additional verification (OTP/call)."
        elif score >= 0.5:
            risk_level = "medium"
            action = "Flag for manual review. Allow with monitoring."
        else:
            risk_level = "low"
            action = "Monitor. No immediate action required."
        
        return FraudAlert(
            alert_id=str(uuid.uuid4()),
            transaction_id=txn.transaction_id,
            account_id=txn.account_id,
            fraud_score=score,
            risk_level=risk_level,
            fraud_type=fraud_type,
            description=f"Suspicious {txn.transaction_type} of {txn.amount} {txn.currency}",
            indicators=indicators,
            recommended_action=action,
            confidence=min(0.95, score + 0.1),
        )
    
    def _build_behavior_profile(
        self,
        profile: CustomerProfile,
        transactions: list[TransactionRecord],
    ) -> BehaviorProfile:
        """Build a behavior profile from transaction history."""
        amounts = [t.amount for t in transactions]
        
        # Spending pattern classification
        avg_amount = np.mean(amounts) if amounts else 0
        if avg_amount > 5000:
            pattern = "high_spender"
        elif avg_amount > 1000:
            pattern = "moderate_spender"
        else:
            pattern = "conservative_spender"
        
        # Velocity score (transactions per hour)
        velocity_score = min(1.0, len(transactions) / (self.VELOCITY_THRESHOLD * 24))
        
        # Amount anomaly score
        if len(amounts) > 1:
            std = float(np.std(amounts))
            mean = float(np.mean(amounts))
            max_z = max(abs(a - mean) / std if std > 0 else 0 for a in amounts)
            amount_anomaly = min(1.0, max_z / self.AMOUNT_Z_THRESHOLD)
        else:
            amount_anomaly = 0.0
        
        # Geographic risk
        countries = {t.location_country for t in transactions if t.location_country}
        familiar = set(profile.typical_countries)
        new_countries = countries - familiar
        geo_risk = min(1.0, len(new_countries) * 0.3)
        
        # Channel risk
        channels = {t.channel for t in transactions}
        familiar_channels = set(profile.typical_channels)
        new_channels = channels - familiar_channels
        channel_risk = min(1.0, len(new_channels) * 0.25)
        
        # Overall risk
        overall = (velocity_score * 0.2 + amount_anomaly * 0.35 +
                   geo_risk * 0.25 + channel_risk * 0.2)
        
        # Identify anomalous features
        anomalous = []
        if velocity_score > 0.5:
            anomalous.append("high_velocity")
        if amount_anomaly > 0.5:
            anomalous.append("unusual_amounts")
        if geo_risk > 0.3:
            anomalous.append("new_geographies")
        if channel_risk > 0.3:
            anomalous.append("new_channels")
        
        return BehaviorProfile(
            account_id=profile.account_id,
            spending_pattern=pattern,
            velocity_score=round(velocity_score, 4),
            amount_anomaly_score=round(amount_anomaly, 4),
            geo_risk_score=round(geo_risk, 4),
            channel_risk_score=round(channel_risk, 4),
            overall_risk_score=round(overall, 4),
            anomalous_features=anomalous,
        )
    
    def _detect_anomalies(
        self,
        transactions: list[TransactionRecord],
        profile: CustomerProfile | None,
        threshold: float,
    ) -> list[FraudAlert]:
        """
        Detect anomalies in a batch of transactions.
        Uses statistical methods (production: Isolation Forest).
        """
        if not transactions:
            return []
        
        alerts = []
        amounts = [t.amount for t in transactions]
        mean_amount = float(np.mean(amounts))
        std_amount = float(np.std(amounts)) if len(amounts) > 1 else 1.0
        
        # Group by account for velocity check
        account_txns: dict[str, list[TransactionRecord]] = defaultdict(list)
        for txn in transactions:
            account_txns[txn.account_id].append(txn)
        
        for txn in transactions:
            anomaly_indicators: list[str] = []
            anomaly_score = 0.0
            
            # Z-score anomaly
            if std_amount > 0:
                z = abs(txn.amount - mean_amount) / std_amount
                if z > self.AMOUNT_Z_THRESHOLD:
                    anomaly_score += min(0.5, z / 10)
                    anomaly_indicators.append(f"Z-score: {z:.2f} (threshold: {self.AMOUNT_Z_THRESHOLD})")
            
            # Velocity anomaly
            acct_count = len(account_txns.get(txn.account_id, []))
            if acct_count > self.VELOCITY_THRESHOLD:
                vel_score = min(0.5, acct_count / (self.VELOCITY_THRESHOLD * 3))
                anomaly_score += vel_score
                anomaly_indicators.append(f"Velocity: {acct_count} transactions (threshold: {self.VELOCITY_THRESHOLD})")
            
            if anomaly_score >= threshold:
                alert = self._create_alert(txn, anomaly_score, anomaly_indicators, "anomaly")
                alerts.append(alert)
        
        return alerts
    
    def _generate_summary(self, response: FraudResponse) -> dict[str, Any]:
        """Generate fraud detection summary."""
        summary: dict[str, Any] = {
            "analysis_type": response.analysis_type,
            "total_analyzed": response.total_transactions_analyzed,
            "total_flagged": response.flagged_count,
            "flag_rate": (
                round(response.flagged_count / response.total_transactions_analyzed, 4)
                if response.total_transactions_analyzed > 0 else 0
            ),
        }
        
        if response.alerts:
            risk_counts = defaultdict(int)
            for alert in response.alerts:
                risk_counts[alert.risk_level] += 1
            summary["risk_distribution"] = dict(risk_counts)
            
            type_counts = defaultdict(int)
            for alert in response.alerts:
                type_counts[alert.fraud_type] += 1
            summary["fraud_type_distribution"] = dict(type_counts)
        
        return summary
