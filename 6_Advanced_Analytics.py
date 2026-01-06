import streamlit as st
import pandas as pd
import numpy as np
from utils.db import fetch_data

st.set_page_config(page_title="Advanced Analytics & BI Command Center", layout="wide")

st.title("Advanced Analytics & Business Intelligence Command Center")

# =====================================================
# QUESTION 26 – PREDICTIVE ANALYTICS DASHBOARD
# =====================================================
st.header("Question 26: Predictive Analytics Dashboard")

sales_ts = fetch_data("""
SELECT
    strftime('%Y-%m', order_date) AS month,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY month
ORDER BY month
""")

sales_ts["month"] = pd.to_datetime(sales_ts["month"])
sales_ts["forecast"] = sales_ts["revenue"].rolling(3).mean()

st.subheader("Sales Forecast (Moving Average Model)")
st.line_chart(sales_ts.set_index("month")[["revenue", "forecast"]])

st.caption(
    "A rolling average forecast is used for short-term sales prediction and demand planning."
)

# Churn Proxy
churn = fetch_data("""
SELECT
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(DISTINCT CASE WHEN order_date >= date('now','-90 day') THEN customer_id END) AS active_customers
FROM transactions
""")

churn_rate = 1 - (churn.active_customers[0] / churn.total_customers[0])

st.metric("Estimated Customer Churn Risk", f"{churn_rate:.2%}")

# =====================================================
# QUESTION 27 – MARKET INTELLIGENCE DASHBOARD
# =====================================================
st.header("Question 27: Market Intelligence Dashboard")

pricing = fetch_data("""
SELECT
    p.category,
    AVG(t.final_amount_inr) AS avg_price,
    SUM(t.final_amount_inr) AS revenue
FROM transactions t
JOIN products p ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY avg_price DESC
""")

st.subheader("Category Pricing Intelligence")
st.bar_chart(pricing.set_index("category")["avg_price"])

st.caption(
    "Internal pricing benchmarks highlight premium and mass-market category positioning."
)

# =====================================================
# QUESTION 28 – CROSS-SELLING & UPSELLING ANALYTICS
# =====================================================
st.header("Question 28: Cross-selling & Upselling Dashboard")

cross_sell = fetch_data("""
SELECT
    product_id,
    COUNT(DISTINCT customer_id) AS customer_count,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY product_id
ORDER BY customer_count DESC
LIMIT 10
""")

st.subheader("Top Cross-Sell Candidates (High Repeat Buyers)")
st.bar_chart(cross_sell.set_index("product_id")["customer_count"])

st.caption(
    "Products purchased by many unique customers are strong candidates for bundles and recommendations."
)

# =====================================================
# QUESTION 29 – SEASONAL PLANNING DASHBOARD
# =====================================================
st.header("Question 29: Seasonal Planning Dashboard")

seasonality = fetch_data("""
SELECT
    strftime('%m', order_date) AS month,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY month
ORDER BY month
""")

seasonality["month"] = seasonality["month"].astype(int)

st.subheader("Monthly Seasonality Pattern")
st.bar_chart(seasonality.set_index("month")["revenue"])

st.caption(
    "Seasonal revenue peaks inform inventory planning, promotional calendars, and workforce allocation."
)

# =====================================================
# QUESTION 30 – BUSINESS INTELLIGENCE COMMAND CENTER
# =====================================================
st.header("Question 30: Business Intelligence Command Center")

kpi = fetch_data("""
SELECT
    SUM(final_amount_inr) AS revenue,
    COUNT(DISTINCT customer_id) AS customers,
    COUNT(transaction_id) AS transactions,
    AVG(final_amount_inr) AS aov
FROM transactions
""")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{kpi.revenue[0]:,.0f}")
col2.metric("Active Customers", f"{kpi.customers[0]:,}")
col3.metric("Total Orders", f"{kpi.transactions[0]:,}")
col4.metric("Average Order Value", f"₹{kpi.aov[0]:,.0f}")

# Automated Alerts
if churn_rate > 0.30:
    st.error("High churn risk detected - retention action required")

if sales_ts["revenue"].iloc[-1] < sales_ts["revenue"].mean():
    st.warning("Revenue below historical average")

st.success(
    "Command Center integrates financial, customer, operational, and predictive insights for executive decision-making."
)
