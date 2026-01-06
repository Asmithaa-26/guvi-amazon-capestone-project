import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.db import fetch_data

st.set_page_config(page_title="Executive Dashboard", layout="wide")

st.title("Executive Dashboard (Questions 1–5)")

# -----------------------------
# QUESTION 1
# Executive Summary Dashboard
# -----------------------------
st.header("Question 1: Executive Summary")

kpi = fetch_data("""
SELECT
    SUM(final_amount_inr) AS revenue,
    COUNT(DISTINCT customer_id) AS customers,
    COUNT(DISTINCT transaction_id) AS orders,
    AVG(final_amount_inr) AS aov
FROM transactions
""")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Revenue (INR)", f"{kpi.revenue.iloc[0]:,.0f}")
col2.metric("Active Customers", f"{kpi.customers.iloc[0]:,}")
col3.metric("Total Orders", f"{kpi.orders.iloc[0]:,}")
col4.metric("Avg Order Value", f"{kpi.aov.iloc[0]:.2f}")

yoy = fetch_data("""
SELECT
    strftime('%Y', order_date) AS year,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY year
ORDER BY year
""")

fig, ax = plt.subplots()
ax.plot(yoy.year, yoy.revenue, marker='o')
ax.set_title("Year-over-Year Revenue Trend")
ax.set_xlabel("Year")
ax.set_ylabel("Revenue")
st.pyplot(fig)

top_cat = fetch_data("""
SELECT category, SUM(final_amount_inr) revenue
FROM transactions
GROUP BY category
ORDER BY revenue DESC
LIMIT 5
""")

st.subheader("Top Performing Categories")
st.bar_chart(top_cat.set_index("category"))

# -----------------------------
# QUESTION 2
# Real-time Business Performance
# -----------------------------
st.header("Question 2: Business Performance Monitor")

current = fetch_data("""
SELECT
    SUM(final_amount_inr) AS revenue,
    COUNT(DISTINCT customer_id) AS customers
FROM transactions
WHERE strftime('%Y-%m', order_date) =
      (SELECT MAX(strftime('%Y-%m', order_date)) FROM transactions)
""")

TARGET_REVENUE = 5_000_000  # documented business target

c1, c2, c3 = st.columns(3)
c1.metric("Current Month Revenue", f"{current.revenue.iloc[0]:,.0f}")
c2.metric("Revenue Target", f"{TARGET_REVENUE:,.0f}")
c3.metric("Revenue Run Rate", f"{current.revenue.iloc[0] * 12:,.0f}")

if current.revenue.iloc[0] < TARGET_REVENUE:
    st.error("Revenue below target")
else:
    st.success("Revenue on track")

# -----------------------------
# QUESTION 3
# Strategic Overview (C-Level)
# -----------------------------
st.header("Question 3: Strategic Overview")

market_share = fetch_data("""
SELECT category, SUM(final_amount_inr) revenue
FROM transactions
GROUP BY category
""")

fig, ax = plt.subplots()
ax.pie(
    market_share.revenue,
    labels=market_share.category,
    autopct='%1.1f%%',
    startangle=90
)
ax.set_title("Market Share by Category")
st.pyplot(fig)

geo = fetch_data("""
SELECT customer_state, SUM(final_amount_inr) revenue
FROM transactions
GROUP BY customer_state
ORDER BY revenue DESC
LIMIT 10
""")

st.subheader("Top States by Revenue")
st.bar_chart(geo.set_index("customer_state"))

# -----------------------------
# QUESTION 4
# Financial Performance Dashboard
# -----------------------------
st.header("Question 4: Financial Performance")

finance = fetch_data("""
SELECT category, SUM(final_amount_inr) revenue
FROM transactions
GROUP BY category
""")

finance["estimated_profit"] = finance.revenue * 0.25  # documented assumption

fig, ax = plt.subplots()
ax.bar(finance.category, finance.revenue, label="Revenue")
ax.bar(finance.category, finance.estimated_profit, label="Estimated Profit")
ax.legend()
ax.set_title("Revenue vs Estimated Profit by Category")
ax.tick_params(axis='x', rotation=45)
st.pyplot(fig)

forecast = yoy.copy()
forecast["forecast"] = forecast.revenue.rolling(3).mean()

fig, ax = plt.subplots()
ax.plot(forecast.year, forecast.revenue, label="Actual")
ax.plot(forecast.year, forecast.forecast, linestyle="--", label="Forecast")
ax.legend()
ax.set_title("Revenue Forecast Trend")
st.pyplot(fig)

# -----------------------------
# QUESTION 5
# Growth Analytics Dashboard
# -----------------------------
st.header("Question 5: Growth Analytics")

cust_growth = fetch_data("""
SELECT
    strftime('%Y', order_date) AS year,
    COUNT(DISTINCT customer_id) AS customers
FROM transactions
GROUP BY year
ORDER BY year
""")

fig, ax = plt.subplots()
ax.plot(cust_growth.year, cust_growth.customers, marker='o')
ax.set_title("Customer Growth Over Time")
ax.set_xlabel("Year")
ax.set_ylabel("Customers")
st.pyplot(fig)

products = fetch_data("""
SELECT
    strftime('%Y', order_date) AS year,
    COUNT(DISTINCT product_id) AS products
FROM transactions
GROUP BY year
""")

st.subheader("Product Portfolio Expansion")
st.bar_chart(products.set_index("year"))
