"""
Market & Customer Intelligence Agent
=====================================

Customer segmentation, product profitability analysis, and demand forecasting.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

import numpy as np

from bank_ai_suite.agents.base_agent import BaseAgent
from bank_ai_suite.core.config.constants import AgentType
from .schemas import (
    MarketRequest, MarketResponse,
    CustomerData, ProductData, TimeSeriesPoint,
    CustomerSegment, ProductProfitability, ForecastResult,
)


logger = logging.getLogger("bankmind.agent.market")


class MarketAgent(BaseAgent[MarketRequest, MarketResponse]):
    """
    Market & Customer Intelligence Agent
    
    Capabilities:
    - Customer segmentation (K-Means inspired)
    - Product profitability analysis
    - Revenue/demand forecasting (trend + seasonal decomposition)
    - Customer lifetime value estimation
    """
    
    SEGMENT_NAMES = [
        "Premium Elite", "Active Digital", "Stable Traditional",
        "Growth Potential", "Cost Sensitive", "At Risk",
        "New Customers", "High Value", "Dormant", "Mass Market",
    ]
    
    PRODUCT_RECOMMENDATIONS = {
        "Premium Elite": ["wealth_management", "premium_cards", "investment"],
        "Active Digital": ["digital_savings", "mobile_payments", "online_loans"],
        "Stable Traditional": ["fixed_deposits", "insurance", "regular_savings"],
        "Growth Potential": ["personal_loans", "credit_cards", "savings_accounts"],
        "Cost Sensitive": ["basic_savings", "microloans", "mobile_banking"],
        "At Risk": ["retention_offers", "loyalty_rewards", "fee_waivers"],
    }
    
    @property
    def agent_type(self) -> AgentType:
        return AgentType.MARKET
    
    def get_capabilities(self) -> list[str]:
        return [
            "customer_segmentation",
            "product_profitability",
            "demand_forecasting",
            "lifetime_value_estimation",
            "churn_prediction",
        ]
    
    async def process(self, request: MarketRequest) -> MarketResponse:
        """Process market analysis request."""
        response = MarketResponse(
            request_id=request.request_id,
            agent_type=self.agent_type.value,
            analysis_type=request.analysis_type,
        )
        
        if request.analysis_type == "segmentation" and request.customer_data:
            response.segments = self._segment_customers(
                request.customer_data, request.num_segments
            )
            response.results = {
                "segments": [s.model_dump() for s in response.segments]
            }
        
        elif request.analysis_type == "product_profitability" and request.product_data:
            response.product_profitability = [
                self._analyze_product(p) for p in request.product_data
            ]
            response.results = {
                "products": [p.model_dump() for p in response.product_profitability]
            }
        
        elif request.analysis_type == "forecasting" and request.time_series:
            response.forecasts = [
                self._forecast(request.time_series, request.forecast_periods)
            ]
            response.results = {
                "forecasts": [f.model_dump() for f in response.forecasts]
            }
        
        response.market_summary = self._build_summary(response)
        
        return response
    
    def _segment_customers(
        self,
        customers: list[CustomerData],
        num_segments: int,
    ) -> list[CustomerSegment]:
        """
        Segment customers using feature-based clustering.
        
        Production: Use scikit-learn KMeans with standardized features.
        """
        if not customers:
            return []
        
        n = len(customers)
        num_segments = min(num_segments, n, len(self.SEGMENT_NAMES))
        
        # Feature extraction
        features = []
        for c in customers:
            features.append([
                c.account_balance,
                c.num_products,
                c.tenure_months,
                c.transaction_frequency,
                c.digital_engagement_score,
                c.satisfaction_score or 0.5,
            ])
        
        feature_array = np.array(features)
        
        # Normalize features
        mins = feature_array.min(axis=0)
        maxs = feature_array.max(axis=0)
        ranges = maxs - mins
        ranges[ranges == 0] = 1
        normalized = (feature_array - mins) / ranges
        
        # Simple segmentation by composite score quantiles
        composite_scores = normalized.mean(axis=1)
        quantiles = np.quantile(composite_scores, np.linspace(0, 1, num_segments + 1))
        
        # Assign segments
        assignments = np.digitize(composite_scores, quantiles[1:-1])
        
        # Build segment profiles
        segments: list[CustomerSegment] = []
        for seg_id in range(num_segments):
            mask = assignments == seg_id
            seg_customers = [c for c, m in zip(customers, mask) if m]
            
            if not seg_customers:
                continue
            
            size = len(seg_customers)
            seg_name = self.SEGMENT_NAMES[seg_id % len(self.SEGMENT_NAMES)]
            
            avg_balance = sum(c.account_balance for c in seg_customers) / size
            avg_products = sum(c.num_products for c in seg_customers) / size
            avg_tenure = sum(c.tenure_months for c in seg_customers) / size
            avg_digital = sum(c.digital_engagement_score for c in seg_customers) / size
            avg_sat = sum(c.satisfaction_score or 0 for c in seg_customers) / size
            
            # Revenue estimation (simplified)
            revenue = avg_balance * 0.05 * size  # 5% of balance as revenue proxy
            
            # Key characteristics
            chars = []
            if avg_balance > np.median([c.account_balance for c in customers]):
                chars.append("High balance holders")
            else:
                chars.append("Lower balance holders")
            if avg_digital > 0.6:
                chars.append("Digitally engaged")
            if avg_tenure > 36:
                chars.append("Long-tenure customers")
            if avg_products > 3:
                chars.append("Multi-product users")
            
            recs = self.PRODUCT_RECOMMENDATIONS.get(
                seg_name, ["general_banking", "savings"]
            )
            
            segments.append(CustomerSegment(
                segment_id=seg_id,
                segment_name=seg_name,
                size=size,
                percentage=round(size / n * 100, 1),
                avg_balance=round(avg_balance, 2),
                avg_products=round(avg_products, 1),
                avg_tenure_months=round(avg_tenure, 0),
                avg_digital_score=round(avg_digital, 2),
                avg_satisfaction=round(avg_sat, 2),
                total_revenue_contribution=round(revenue, 2),
                key_characteristics=chars,
                recommended_products=recs,
            ))
        
        return segments
    
    def _analyze_product(self, product: ProductData) -> ProductProfitability:
        """Analyze profitability of a banking product."""
        profit = product.revenue - product.cost
        margin = profit / product.revenue if product.revenue > 0 else 0
        roi = profit / product.cost if product.cost > 0 else 0
        
        # CLV estimation (simplified: revenue per customer * avg tenure)
        rev_per_customer = product.revenue / product.num_customers if product.num_customers > 0 else 0
        avg_tenure_years = 1 / product.churn_rate if product.churn_rate > 0 else 5
        clv = rev_per_customer * avg_tenure_years * (1 - product.churn_rate)
        
        # Risk level
        if product.churn_rate > 0.15:
            risk = "high"
        elif product.churn_rate > 0.08:
            risk = "medium"
        else:
            risk = "low"
        
        # Recommendation
        if margin > 0.3 and product.growth_rate > 0.05:
            rec = f"INVEST - High performer. Scale distribution and marketing."
        elif margin > 0.15:
            rec = f"MAINTAIN - Solid profitability. Focus on retention."
        elif margin > 0:
            rec = f"OPTIMIZE - Low margin. Review cost structure and pricing."
        else:
            rec = f"REVIEW - Unprofitable. Consider redesign or discontinuation."
        
        return ProductProfitability(
            product_id=product.product_id,
            product_name=product.product_name,
            category=product.category,
            revenue=round(product.revenue, 2),
            cost=round(product.cost, 2),
            profit=round(profit, 2),
            margin=round(margin, 4),
            roi=round(roi, 4),
            customer_lifetime_value=round(clv, 2),
            growth_rate=product.growth_rate,
            risk_level=risk,
            recommendation=rec,
        )
    
    def _forecast(
        self,
        time_series: list[TimeSeriesPoint],
        periods: int,
    ) -> ForecastResult:
        """
        Forecast time series using trend decomposition.
        
        Production: Use Prophet or ARIMA.
        """
        values = [p.value for p in time_series]
        n = len(values)
        
        if n < 2:
            return ForecastResult(
                metric_name=time_series[0].label or "metric" if time_series else "metric",
                forecast_values=[],
                trend="stable",
                confidence_interval_lower=[],
                confidence_interval_upper=[],
                accuracy_metrics={},
            )
        
        # Linear trend
        x = np.arange(n)
        coeffs = np.polyfit(x, values, 1)
        slope = coeffs[0]
        intercept = coeffs[1]
        
        # Determine trend
        if abs(slope) < np.std(values) * 0.01:
            trend = "stable"
        elif slope > 0:
            trend = "upward"
        else:
            trend = "downward"
        
        # Generate forecast
        forecast_values = []
        ci_lower = []
        ci_upper = []
        std = float(np.std(values))
        
        for i in range(periods):
            idx = n + i
            forecast = slope * idx + intercept
            
            # Expanding confidence interval
            uncertainty = std * (1 + i * 0.1)
            
            forecast_values.append({
                "period": i + 1,
                "forecast": round(forecast, 2),
            })
            ci_lower.append(round(forecast - 1.96 * uncertainty, 2))
            ci_upper.append(round(forecast + 1.96 * uncertainty, 2))
        
        # Accuracy on historical data (in-sample)
        predictions = slope * x + intercept
        mape = float(np.mean(np.abs((np.array(values) - predictions) / np.array(values)))) * 100
        rmse = float(np.sqrt(np.mean((np.array(values) - predictions) ** 2)))
        
        return ForecastResult(
            metric_name=time_series[0].label or "metric",
            forecast_values=forecast_values,
            trend=trend,
            confidence_interval_lower=ci_lower,
            confidence_interval_upper=ci_upper,
            accuracy_metrics={
                "mape": round(mape, 2),
                "rmse": round(rmse, 2),
                "r_squared": round(float(1 - np.sum((np.array(values) - predictions) ** 2) / np.sum((np.array(values) - np.mean(values)) ** 2)), 4) if np.var(values) > 0 else 0,
            },
        )
    
    def _build_summary(self, response: MarketResponse) -> dict[str, Any]:
        """Build market intelligence summary."""
        summary: dict[str, Any] = {
            "analysis_type": response.analysis_type,
        }
        
        if response.segments:
            summary["segmentation"] = {
                "num_segments": len(response.segments),
                "largest_segment": max(response.segments, key=lambda s: s.size).segment_name,
                "highest_value": max(
                    response.segments, key=lambda s: s.total_revenue_contribution
                ).segment_name,
            }
        
        if response.product_profitability:
            profitable = [p for p in response.product_profitability if p.profit > 0]
            summary["products"] = {
                "total_analyzed": len(response.product_profitability),
                "profitable": len(profitable),
                "top_performer": max(
                    response.product_profitability, key=lambda p: p.profit
                ).product_name if response.product_profitability else None,
                "total_profit": sum(p.profit for p in response.product_profitability),
            }
        
        if response.forecasts:
            summary["forecast"] = {
                "trend": response.forecasts[0].trend,
                "periods": len(response.forecasts[0].forecast_values),
            }
        
        return summary
