import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.db import fetch_data

st.set_page_config(page_title="Customer Analytics", layout="wide")
st.title("👥 Customer Analytics Dashboard (Q11–Q15)")

# -----------------------------
# QUESTION 11 – RFM SEGMENTATION
# -----------------------------
st.header("Question 11: Customer Segmentation (RFM Analysis)")

rfm = fetch_data("""
SELECT
    customer_id,
    MAX(order_date) AS last_purchase,
    COUNT(transaction_id) AS frequency,
    SUM(final_amount_inr) AS monetary
FROM transactions
GROUP BY customer_id
""")

rfm["last_purchase"] = pd.to_datetime(rfm["last_purchase"])
rfm["recency"] = (pd.Timestamp.today() - rfm["last_purchase"]).dt.days

st.subheader("RFM Distribution")
fig, ax = plt.subplots()
ax.scatter(rfm.frequency, rfm.monetary)
ax.set_xlabel("Frequency")
ax.set_ylabel("Monetary Value")
st.pyplot(fig)

st.info("High-frequency, high-value customers are priority targets for loyalty programs.")

# -----------------------------
# QUESTION 12 – CUSTOMER JOURNEY
# -----------------------------
st.header("Question 12: Customer Journey Analytics")

journey = fetch_data("""
SELECT
    customer_id,
    COUNT(DISTINCT order_date) AS purchase_days,
    COUNT(transaction_id) AS total_orders
FROM transactions
GROUP BY customer_id
""")

st.subheader("Purchase Frequency Pattern")
st.histogram = st.bar_chart(journey.purchase_days.value_counts().sort_index())

st.info("Most customers convert to repeat buyers within limited purchase cycles.")

# -----------------------------
# QUESTION 13 – PRIME ANALYTICS
# -----------------------------
st.header("Question 13: Prime Membership Analytics")

prime = fetch_data("""
SELECT
    is_prime_member,
    COUNT(DISTINCT customer_id) AS customers,
    AVG(final_amount_inr) AS avg_order_value,
    COUNT(transaction_id) AS orders
FROM transactions
GROUP BY is_prime_member
""")

st.subheader("Prime vs Non-Prime Performance")
st.bar_chart(prime.set_index("is_prime_member")[["avg_order_value", "orders"]])

st.success("Prime customers show higher AOV and stronger engagement.")

# -----------------------------
# QUESTION 14 – CUSTOMER RETENTION
# -----------------------------
# -----------------------------
# QUESTION 14 – CUSTOMER RETENTION & COHORT ANALYSIS (FIXED)
# -----------------------------
st.header("Question 14: Customer Retention & Cohort Analysis")

cohort = fetch_data("""
SELECT
    cohort_year,
    COUNT(customer_id) AS customers
FROM (
    SELECT
        customer_id,
        strftime('%Y', MIN(order_date)) AS cohort_year
    FROM transactions
    GROUP BY customer_id
)
GROUP BY cohort_year
ORDER BY cohort_year
""")

st.subheader("Customer Acquisition Cohorts (Year-wise)")
st.line_chart(cohort.set_index("cohort_year"))

st.info(
    "Cohort analysis reveals how different acquisition years contribute "
    "to long-term customer retention and revenue stability."
)

# -----------------------------
# QUESTION 15 – DEMOGRAPHICS & BEHAVIOR
# -----------------------------
st.header("Question 15: Demographics & Behavior Analysis")

demo = fetch_data("""
SELECT
    customer_city,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY customer_city
ORDER BY revenue DESC
LIMIT 10
""")

st.subheader("Top Cities by Customer Revenue")
st.bar_chart(demo.set_index("customer_city")["revenue"])

st.success("Urban metros dominate revenue, but Tier-2 cities show expansion potential.")
