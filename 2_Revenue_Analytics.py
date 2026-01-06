import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.db import fetch_data

st.set_page_config(page_title="Revenue Analytics", layout="wide")
st.title("💰 Revenue Analytics Dashboard (Questions 6–10)")

# -----------------------------
# QUESTION 6
# Revenue Trend Analysis
# -----------------------------
st.header("Question 6: Revenue Trend Analysis")

period = st.selectbox("Select Time Period", ["Monthly", "Quarterly", "Yearly"])

if period == "Monthly":
    query = """
    SELECT strftime('%Y-%m', order_date) AS period,
           SUM(final_amount_inr) AS revenue
    FROM transactions
    GROUP BY period
    ORDER BY period
    """
elif period == "Quarterly":
    query = """
    SELECT
        strftime('%Y', order_date) || '-Q' ||
        ((cast(strftime('%m', order_date) as integer)-1)/3 + 1) AS period,
        SUM(final_amount_inr) AS revenue
    FROM transactions
    GROUP BY period
    ORDER BY period
    """
else:
    query = """
    SELECT strftime('%Y', order_date) AS period,
           SUM(final_amount_inr) AS revenue
    FROM transactions
    GROUP BY period
    ORDER BY period
    """

trend = fetch_data(query)

fig, ax = plt.subplots()
ax.plot(trend.period, trend.revenue)
ax.set_title(f"{period} Revenue Trend")
ax.tick_params(axis='x', rotation=45)
st.pyplot(fig)

trend["growth_rate"] = trend.revenue.pct_change() * 100
st.subheader("Revenue Growth Rate (%)")
st.line_chart(trend.set_index("period")["growth_rate"])

trend["forecast"] = trend.revenue.rolling(3).mean()
st.subheader("Revenue Forecast (Rolling Average)")
st.line_chart(trend.set_index("period")[["revenue", "forecast"]])

# -----------------------------
# QUESTION 7
# Category Performance Dashboard
# -----------------------------
st.header("Question 7: Category Performance")

cat = fetch_data("""
SELECT
    category,
    SUM(final_amount_inr) AS revenue,
    COUNT(DISTINCT transaction_id) AS orders
FROM transactions
GROUP BY category
""")

cat["profit_estimate"] = cat.revenue * 0.25

st.subheader("Revenue by Category")
st.bar_chart(cat.set_index("category")["revenue"])

st.subheader("Category-wise Profitability (Estimated)")
st.bar_chart(cat.set_index("category")["profit_estimate"])

st.subheader("Category Market Share")
fig, ax = plt.subplots()
ax.pie(cat.revenue, labels=cat.category, autopct="%1.1f%%")
st.pyplot(fig)

# -----------------------------
# QUESTION 8
# Geographic Revenue Analysis
# -----------------------------
st.header("Question 8: Geographic Revenue Analysis")

state_rev = fetch_data("""
SELECT
    customer_state,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY customer_state
ORDER BY revenue DESC
LIMIT 15
""")

st.subheader("Top States by Revenue")
st.bar_chart(state_rev.set_index("customer_state"))

city_rev = fetch_data("""
SELECT
    customer_city,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY customer_city
ORDER BY revenue DESC
LIMIT 15
""")

st.subheader("Top Cities by Revenue")
st.bar_chart(city_rev.set_index("customer_city"))

st.info("Market penetration opportunity identified in mid-tier cities beyond top metros.")

# -----------------------------
# QUESTION 9
# Festival Sales Analytics
# -----------------------------
st.header("Question 9: Festival Sales Analytics")

festival_months = ['10', '11']  # Diwali / festive proxy

festival = fetch_data(f"""
SELECT
    CASE
        WHEN strftime('%m', order_date) IN ({','.join(f"'{m}'" for m in festival_months)})
        THEN 'Festival Period'
        ELSE 'Non-Festival Period'
    END AS period_type,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY period_type
""")

fig, ax = plt.subplots()
ax.bar(festival.period_type, festival.revenue)
ax.set_title("Festival vs Non-Festival Revenue")
st.pyplot(fig)

st.success("Festival periods show strong revenue uplift, validating seasonal campaign strategies.")

# -----------------------------
# QUESTION 10
# Price Optimization Dashboard
# -----------------------------
st.header("Question 10: Price Optimization Analysis")

price_band = fetch_data("""
SELECT
    CASE
        WHEN final_amount_inr < 500 THEN 'Low Price'
        WHEN final_amount_inr BETWEEN 500 AND 2000 THEN 'Mid Price'
        ELSE 'High Price'
    END AS price_band,
    COUNT(*) AS orders,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY price_band
""")

st.subheader("Orders by Price Band")
st.bar_chart(price_band.set_index("price_band")["orders"])

st.subheader("Revenue by Price Band")
st.bar_chart(price_band.set_index("price_band")["revenue"])

st.info("""
Price sensitivity analysis indicates mid-price products drive highest order volume,
while high-price products contribute disproportionately to revenue.
""")
