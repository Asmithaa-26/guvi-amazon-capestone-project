import streamlit as st
import matplotlib.pyplot as plt
from utils.db import fetch_data

st.set_page_config(page_title="Operations & Logistics", layout="wide")
st.title("Operations & Logistics Analytics (Questions 21–25)")

# =====================================================
# QUESTION 21 – DELIVERY PERFORMANCE (Order Load Proxy)
# =====================================================
st.header("Question 21: Delivery Performance Dashboard")

delivery_perf = fetch_data("""
SELECT
    strftime('%Y-%m', order_date) AS month,
    COUNT(transaction_id) AS orders
FROM transactions
GROUP BY month
ORDER BY month
""")

st.subheader("Monthly Order Load (Delivery Stress Indicator)")
st.line_chart(delivery_perf.set_index("month"))

st.caption(
    "Delivery performance is inferred using order volume trends. "
    "Higher volumes indicate potential delivery bottlenecks."
)

# =====================================================
# QUESTION 22 – PAYMENT ANALYTICS
# =====================================================
st.header("Question 22: Payment Analytics Dashboard")

payment = fetch_data("""
SELECT
    payment_method,
    COUNT(transaction_id) AS transactions,
    SUM(final_amount_inr) AS revenue
FROM transactions
GROUP BY payment_method
ORDER BY revenue DESC
""")

col1, col2 = st.columns(2)

with col1:
    fig, ax = plt.subplots()
    ax.pie(payment["transactions"],
           labels=payment["payment_method"],
           autopct="%1.1f%%")
    ax.set_title("Payment Method Preference")
    st.pyplot(fig)

with col2:
    st.subheader("Revenue by Payment Method")
    st.bar_chart(payment.set_index("payment_method")["revenue"])

# ----------------------------------
# QUESTION 23 – RETURN & CANCELLATION ANALYTICS (PROXY)
# ----------------------------------
st.header("Question 23: Return & Cancellation Analysis")

return_proxy = fetch_data("""
SELECT
    p.category AS product_category,
    COUNT(t.transaction_id) AS orders,
    SUM(t.final_amount_inr) AS revenue
FROM transactions t
JOIN products p
    ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY orders DESC
""")

st.subheader("High-Risk Categories (Order Concentration Proxy)")
st.bar_chart(return_proxy.set_index("product_category")["orders"])

st.caption(
    "Categories with disproportionately high order volumes are monitored for return and cancellation risks."
)

# =====================================================
# QUESTION 24 – CUSTOMER SERVICE LOAD (Proxy)
# =====================================================
st.header("Question 24: Customer Service Dashboard")

service_proxy = fetch_data("""
SELECT
    strftime('%Y-%m', order_date) AS month,
    COUNT(DISTINCT customer_id) AS active_customers,
    COUNT(transaction_id) AS orders
FROM transactions
GROUP BY month
ORDER BY month
""")

st.subheader("Customer Activity vs Order Volume")
st.line_chart(service_proxy.set_index("month")[["active_customers", "orders"]])

st.caption(
    "Customer service demand scales with order and customer activity."
)

# ----------------------------------
# QUESTION 25 – SUPPLY CHAIN ANALYTICS (PROXY)
# ----------------------------------
st.header("Question 25: Supply Chain & Vendor Risk Analytics")

supply_chain = fetch_data("""
SELECT
    p.category AS product_category,
    COUNT(DISTINCT t.product_id) AS sku_count,
    SUM(t.final_amount_inr) AS revenue
FROM transactions t
JOIN products p
    ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY revenue DESC
""")

st.subheader("Revenue Concentration by Category (Supply Risk Proxy)")
st.bar_chart(supply_chain.set_index("product_category")["revenue"])

st.subheader("SKU Concentration by Category")
st.bar_chart(supply_chain.set_index("product_category")["sku_count"])

st.caption(
    "Categories with high revenue concentration and limited SKU diversity represent potential supply chain risk."
)
