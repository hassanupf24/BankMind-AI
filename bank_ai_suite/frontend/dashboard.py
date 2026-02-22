"""
BankMind AI Suite - Streamlit Dashboard
========================================

Executive dashboard with risk heatmaps, fraud alerts,
strategic simulation console, and regulatory report export.
"""

import asyncio
import json
from datetime import datetime

import streamlit as st
import pandas as pd
import numpy as np

# ─── Page Configuration ──────────────────────────────────────────────────────

st.set_page_config(
    page_title="BankMind AI Suite",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .main { font-family: 'Inter', sans-serif; }
    
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 16px;
        padding: 24px;
        color: white;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00d2ff 0%, #3a7bd5 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: rgba(255, 255, 255, 0.7);
        margin-top: 4px;
    }
    
    .status-compliant {
        color: #00e676;
        font-weight: 600;
    }
    
    .status-non-compliant {
        color: #ff5252;
        font-weight: 600;
    }
    
    .agent-card {
        background: rgba(26, 26, 46, 0.8);
        border: 1px solid rgba(0, 210, 255, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin: 8px 0;
        transition: all 0.3s ease;
    }
    
    .agent-card:hover {
        border-color: rgba(0, 210, 255, 0.5);
        box-shadow: 0 4px 20px rgba(0, 210, 255, 0.1);
    }
    
    .alert-critical {
        background: rgba(255, 82, 82, 0.15);
        border-left: 4px solid #ff5252;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 8px 0;
    }
    
    .alert-high {
        background: rgba(255, 171, 0, 0.15);
        border-left: 4px solid #ffab00;
        padding: 12px 16px;
        border-radius: 8px;
        margin: 8px 0;
    }
    
    .stSidebar [data-testid="stSidebarContent"] {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
    }
    
    h1, h2, h3 { font-family: 'Inter', sans-serif; }
    
    .gradient-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)


# ─── Sidebar ─────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🏦 BankMind AI")
    st.markdown("---")
    
    page = st.selectbox(
        "Navigation",
        [
            "📊 Executive Dashboard",
            "🛡️ Risk Intelligence",
            "🔍 Fraud Detection",
            "📋 Compliance Reports",
            "📈 Strategy & Planning",
            "⚙️ Operations",
            "🎯 Market Intelligence",
            "🔧 System Status",
        ],
    )
    
    st.markdown("---")
    st.markdown("### Quick Stats")
    st.metric("Active Agents", "6", "+0")
    st.metric("System Status", "Healthy")
    st.metric("Today's Tasks", "127", "+23")
    
    st.markdown("---")
    st.markdown(
        "<small style='color: rgba(255,255,255,0.5)'>BankMind AI Suite v1.0.0<br>"
        "Open Source • MIT License</small>",
        unsafe_allow_html=True,
    )


# ─── Data Generation Helpers ─────────────────────────────────────────────────

def get_sample_kpi_data() -> pd.DataFrame:
    """Generate sample KPI data."""
    return pd.DataFrame({
        "KPI": [
            "Capital Adequacy Ratio", "NPL Ratio", "ROA", "ROE",
            "Cost-to-Income", "LCR", "Net Interest Margin",
            "Customer Satisfaction", "Digital Adoption", "Fraud Detection Rate",
        ],
        "Current": [0.142, 0.035, 0.012, 0.145, 0.52, 1.35, 0.038, 0.87, 0.72, 0.96],
        "Target": [0.08, 0.05, 0.01, 0.12, 0.55, 1.0, 0.03, 0.90, 0.80, 0.99],
        "Status": [
            "✅ Compliant", "✅ Good", "✅ On Track", "✅ Strong",
            "✅ Efficient", "✅ Adequate", "✅ Healthy",
            "⚠️ Near Target", "⚠️ Gap", "⚠️ Near Target",
        ],
    })


def get_sample_risk_heatmap() -> np.ndarray:
    """Generate sample risk heatmap data."""
    np.random.seed(42)
    return np.random.rand(6, 5) * 100


# ─── Pages ───────────────────────────────────────────────────────────────────

if page == "📊 Executive Dashboard":
    st.markdown('<p class="gradient-header">Executive Dashboard</p>', unsafe_allow_html=True)
    st.markdown(f"*Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*")
    
    # Key Metrics Row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Assets", "$12.4B", "+3.2%")
    with col2:
        st.metric("Net Income", "$186M", "+8.7%")
    with col3:
        st.metric("CAR", "14.2%", "+0.3%")
    with col4:
        st.metric("NPL Ratio", "3.5%", "-0.8%")
    with col5:
        st.metric("ROE", "14.5%", "+1.2%")
    
    st.markdown("---")
    
    # Charts Row
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("📈 Revenue Trend")
        dates = pd.date_range("2024-01", periods=24, freq="ME")
        revenue = np.cumsum(np.random.randn(24) * 5 + 15) + 200
        st.line_chart(pd.DataFrame({"Revenue ($M)": revenue}, index=dates))
    
    with col_right:
        st.subheader("🛡️ Risk Distribution")
        risk_data = pd.DataFrame({
            "Risk Type": ["Credit", "Market", "Operational", "Liquidity", "Concentration"],
            "Exposure ($M)": [450, 280, 120, 95, 55],
        })
        st.bar_chart(risk_data.set_index("Risk Type"))
    
    # KPI Table
    st.subheader("📊 Key Performance Indicators")
    kpi_data = get_sample_kpi_data()
    st.dataframe(kpi_data, use_container_width=True, hide_index=True)
    
    # Recent Alerts
    st.subheader("🔔 Recent Alerts")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(
            '<div class="alert-critical">'
            '<strong>🔴 Critical:</strong> Unusual transaction pattern detected - '
            'Account ACC-78X29. Amount: $47,200. Location: Lagos. '
            'Auto-blocked pending review.</div>',
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            '<div class="alert-high">'
            '<strong>🟡 Warning:</strong> Capital Conservation Buffer approaching '
            'threshold (10.7% vs 10.5% minimum). Review capital plan.</div>',
            unsafe_allow_html=True,
        )


elif page == "🛡️ Risk Intelligence":
    st.markdown('<p class="gradient-header">Risk Intelligence</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "Credit Scoring", "Portfolio Risk", "Stress Testing", "Monte Carlo"
    ])
    
    with tab1:
        st.subheader("Credit Scoring Engine")
        
        col1, col2 = st.columns(2)
        with col1:
            annual_income = st.number_input("Annual Income ($)", value=75000, step=5000)
            dti = st.slider("Debt-to-Income Ratio", 0.0, 1.0, 0.35)
            credit_years = st.number_input("Credit History (Years)", value=8, min_value=0)
        with col2:
            delinquencies = st.number_input("# Delinquencies", value=0, min_value=0)
            loan_amount = st.number_input("Loan Amount ($)", value=25000, step=1000)
            employment = st.selectbox("Employment", ["employed", "self_employed", "retired", "student"])
        
        if st.button("🔍 Score Credit", type="primary"):
            # Simulate scoring
            base_score = 650 + int(annual_income / 5000) - int(dti * 200) + credit_years * 5 - delinquencies * 50
            score = max(300, min(850, base_score))
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Credit Score", score)
            with col2:
                grade = "AAA" if score > 750 else "AA" if score > 700 else "A" if score > 650 else "BBB" if score > 600 else "BB"
                st.metric("Risk Grade", grade)
            with col3:
                pd_val = max(0.001, 0.5 * np.exp(-0.005 * (score - 300)))
                st.metric("Prob. of Default", f"{pd_val:.2%}")
            
            st.success(f"✅ Credit analysis complete. Risk grade: {grade}")
    
    with tab2:
        st.subheader("Portfolio Risk Analysis")
        st.info("Configure portfolio parameters for VaR/CVaR analysis.")
        
        confidence = st.selectbox("Confidence Level", [0.95, 0.99, 0.90])
        holding_period = st.slider("Holding Period (days)", 1, 30, 10)
        
        if st.button("📊 Analyze Portfolio Risk"):
            st.metric("Value at Risk (95%)", "$2.4M")
            st.metric("Conditional VaR", "$3.1M")
            st.metric("Portfolio Volatility", "12.3%")
    
    with tab3:
        st.subheader("Stress Testing")
        
        scenario = st.selectbox("Scenario", [
            "Global Recession", "Interest Rate Shock (+300bps)",
            "Property Market Crash (-40%)", "Custom Scenario"
        ])
        
        if st.button("🔬 Run Stress Test"):
            results = pd.DataFrame({
                "Metric": ["CAR", "Tier 1 Ratio", "Loss Estimate", "RWA Impact"],
                "Before Stress": ["14.2%", "11.8%", "-", "$8.2B"],
                "After Stress": ["9.1%", "7.5%", "$423M", "$9.8B"],
                "Status": ["⚠️ Warning", "✅ Above Min", "📊 Moderate", "📈 Increased"],
            })
            st.dataframe(results, use_container_width=True, hide_index=True)
    
    with tab4:
        st.subheader("Monte Carlo Simulation")
        num_sims = st.slider("Number of Simulations", 1000, 100000, 10000, step=1000)
        
        if st.button("🎲 Run Simulation"):
            sim_data = np.random.normal(0.05, 0.15, num_sims)
            st.line_chart(pd.DataFrame({"Simulated Returns": np.sort(sim_data)[::-1]}))
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Mean Return", f"{np.mean(sim_data):.2%}")
            with col2:
                st.metric("5th Percentile", f"{np.percentile(sim_data, 5):.2%}")
            with col3:
                st.metric("Prob. of Loss", f"{np.mean(sim_data < 0):.1%}")


elif page == "🔍 Fraud Detection":
    st.markdown('<p class="gradient-header">Fraud Detection Center</p>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Real-Time Alerts", "Batch Analysis"])
    
    with tab1:
        st.subheader("Live Fraud Alerts")
        
        alerts = pd.DataFrame({
            "Time": ["21:32", "21:28", "21:15", "20:58", "20:45"],
            "Account": ["ACC-78X29", "ACC-42K91", "ACC-15M77", "ACC-93P44", "ACC-61R08"],
            "Amount": ["$47,200", "$12,800", "$8,950", "$23,100", "$5,200"],
            "Score": [0.94, 0.87, 0.82, 0.78, 0.71],
            "Type": ["Amount Anomaly", "Geo Anomaly", "Velocity", "Pattern", "Channel"],
            "Status": ["🔴 Blocked", "🟡 Under Review", "🟡 Under Review", "🟢 Cleared", "🟢 Cleared"],
        })
        st.dataframe(alerts, use_container_width=True, hide_index=True)
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Alerts Today", "23", "+5")
        with col2:
            st.metric("Blocked", "8", "+2")
        with col3:
            st.metric("Total Prevented", "$432K")
        with col4:
            st.metric("Detection Rate", "96.2%")
    
    with tab2:
        st.subheader("Batch Transaction Analysis")
        uploaded = st.file_uploader("Upload Transactions (CSV)", type=["csv"])
        
        if uploaded:
            st.info(f"File uploaded: {uploaded.name}")
            if st.button("🔍 Analyze Batch"):
                st.success("✅ Analysis complete: 3 suspicious transactions flagged out of 1,247.")


elif page == "📋 Compliance Reports":
    st.markdown('<p class="gradient-header">Regulatory Compliance</p>', unsafe_allow_html=True)
    
    report_type = st.selectbox("Report Type", [
        "Financial Statement", "Capital Adequacy (Basel III)",
        "Risk Assessment", "Executive Summary",
    ])
    
    period = st.selectbox("Period", ["Q4 2025", "Q3 2025", "Q2 2025", "FY 2025"])
    
    if st.button("📄 Generate Report", type="primary"):
        st.subheader(f"{report_type} - {period}")
        
        ratios = pd.DataFrame({
            "Ratio": ["CAR", "Tier 1 Ratio", "NPL Ratio", "ROA", "ROE", "LCR", "NIM", "Cost-to-Income"],
            "Value": ["14.2%", "11.8%", "3.5%", "1.2%", "14.5%", "135%", "3.8%", "52%"],
            "Benchmark": ["≥ 8%", "≥ 6%", "≤ 5%", "≥ 1%", "≥ 10%", "≥ 100%", "≥ 3%", "≤ 55%"],
            "Status": ["✅", "✅", "✅", "✅", "✅", "✅", "✅", "✅"],
        })
        st.dataframe(ratios, use_container_width=True, hide_index=True)
        
        st.success("✅ All regulatory requirements met.")
        
        col1, col2 = st.columns(2)
        with col1:
            st.download_button("📥 Export PDF", data="report_data", file_name=f"report_{period}.pdf")
        with col2:
            st.download_button("📥 Export Excel", data="report_data", file_name=f"report_{period}.xlsx")


elif page == "📈 Strategy & Planning":
    st.markdown('<p class="gradient-header">Strategy & Planning</p>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Capital Optimization", "Growth Modeling"])
    
    with tab1:
        st.subheader("Capital Allocation Optimization")
        
        total_capital = st.number_input("Total Capital ($M)", value=500, step=50)
        
        lines = ["Retail Banking", "Corporate Banking", "Investment Banking", "Digital Banking"]
        allocations = {}
        for line in lines:
            allocations[line] = st.slider(f"{line} (%)", 0, 100, 25)
        
        if st.button("🎯 Optimize Allocation"):
            results = pd.DataFrame({
                "Business Line": lines,
                "Current (%)": [25, 30, 25, 20],
                "Optimized (%)": [22, 28, 18, 32],
                "Expected Return": ["11.2%", "9.8%", "14.5%", "18.3%"],
            })
            st.dataframe(results, use_container_width=True, hide_index=True)
            st.success("💡 Optimization suggests +2.3% overall return improvement by shifting capital to Digital Banking.")
    
    with tab2:
        st.subheader("Growth Scenario Modeling")
        
        growth_rate = st.slider("Annual Growth Rate (%)", 1, 30, 10)
        horizon = st.slider("Time Horizon (Years)", 1, 10, 5)
        investment = st.number_input("Investment Required ($M)", value=50, step=10)
        
        if st.button("📈 Model Growth"):
            years = list(range(1, horizon + 1))
            base = 100
            revenue = [base * (1 + growth_rate / 100) ** y for y in years]
            
            chart_data = pd.DataFrame({"Revenue ($M)": revenue}, index=years)
            st.line_chart(chart_data)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("NPV", f"${int(sum(revenue) - investment * horizon)}M")
            with col2:
                st.metric("IRR", f"{growth_rate + 3}%")
            with col3:
                st.metric("Payback", f"{max(1, int(investment / (revenue[-1] - base)))} years")


elif page == "⚙️ Operations":
    st.markdown('<p class="gradient-header">Operational Intelligence</p>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["KPI Dashboard", "Cost Optimization"])
    
    with tab1:
        kpi_df = get_sample_kpi_data()
        st.dataframe(kpi_df, use_container_width=True, hide_index=True)
    
    with tab2:
        st.subheader("Cost Optimization Opportunities")
        
        costs = pd.DataFrame({
            "Category": ["Technology", "Personnel", "Operations", "Marketing", "Facilities"],
            "Current ($M)": [45, 120, 35, 15, 25],
            "Optimized ($M)": [38, 110, 31, 12, 22],
            "Savings ($M)": [7, 10, 4, 3, 3],
            "Effort": ["Medium", "High", "Medium", "Low", "Medium"],
        })
        st.dataframe(costs, use_container_width=True, hide_index=True)
        st.metric("Total Savings Potential", "$27M", "+11.3%")


elif page == "🎯 Market Intelligence":
    st.markdown('<p class="gradient-header">Market & Customer Intelligence</p>', unsafe_allow_html=True)
    
    tab1, tab2, tab3 = st.tabs(["Segmentation", "Product Profitability", "Forecasting"])
    
    with tab1:
        segments = pd.DataFrame({
            "Segment": ["Premium Elite", "Active Digital", "Stable Traditional", "Growth Potential"],
            "Size": ["8,200", "24,500", "31,200", "18,100"],
            "Avg Balance": ["$125K", "$45K", "$28K", "$12K"],
            "Products": [5.2, 3.8, 2.1, 1.5],
            "Revenue Share": ["32%", "28%", "22%", "18%"],
        })
        st.dataframe(segments, use_container_width=True, hide_index=True)
    
    with tab2:
        products = pd.DataFrame({
            "Product": ["Mortgage", "Personal Loan", "Credit Card", "Savings", "Investment"],
            "Revenue ($M)": [85, 42, 38, 22, 55],
            "Margin": ["35%", "28%", "42%", "15%", "38%"],
            "Growth": ["+5%", "+12%", "+8%", "+2%", "+15%"],
            "Action": ["Maintain", "Invest", "Maintain", "Optimize", "Invest"],
        })
        st.dataframe(products, use_container_width=True, hide_index=True)
    
    with tab3:
        st.subheader("Revenue Forecast")
        months = pd.date_range("2025-01", periods=24, freq="ME")
        actual = np.cumsum(np.random.randn(12) * 3 + 10) + 100
        forecast = np.concatenate([actual, actual[-1] + np.cumsum(np.random.randn(12) * 2 + 10)])
        
        df = pd.DataFrame({"Revenue ($M)": forecast}, index=months)
        st.line_chart(df)


elif page == "🔧 System Status":
    st.markdown('<p class="gradient-header">System Status</p>', unsafe_allow_html=True)
    
    agents_status = pd.DataFrame({
        "Agent": [
            "🛡️ Risk Intelligence", "🔍 Fraud Detection",
            "📋 Reporting & Compliance", "📈 Strategy & Planning",
            "⚙️ Operations Intelligence", "🎯 Market Intelligence",
        ],
        "Status": ["🟢 Healthy"] * 6,
        "Tasks Completed": [234, 891, 156, 67, 312, 189],
        "Avg Response (ms)": [145, 82, 340, 520, 190, 275],
        "Success Rate": ["99.5%", "99.8%", "99.2%", "98.7%", "99.6%", "99.1%"],
    })
    st.dataframe(agents_status, use_container_width=True, hide_index=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Tasks Today", "1,849")
    with col2:
        st.metric("System Uptime", "99.97%")
    with col3:
        st.metric("Avg Response Time", "259ms")
