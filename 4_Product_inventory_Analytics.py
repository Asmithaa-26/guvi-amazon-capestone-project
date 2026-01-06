import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from utils.db import fetch_data

st.set_page_config(page_title="Product & Inventory Analytics", layout="wide")
st.title("Product & Inventory Analytics (Q16–Q20)")

# -----------------------------
# QUESTION 16 – PRODUCT PERFORMANCE
# -----------------------------
st.header("Question 16: Product Performance Dashboard")

products = fetch_data("""
SELECT
    product_id,
    product_name,
    category,
    SUM(final_amount_inr) AS revenue,
    COUNT(transaction_id) AS units_sold,
    AVG(product_rating) AS avg_rating
FROM transactions
GROUP BY product_id, product_name, category
ORDER BY revenue DESC
LIMIT 10
""")

st.subheader("Top 10 Products by Revenue")
st.bar_chart(products.set_index("product_name")["revenue"])

# -----------------------------
# QUESTION 17 – BRAND ANALYTICS
# -----------------------------
st.header("Question 17: Brand Analytics")

brand = fetch_data("""
SELECT
    brand,
    SUM(final_amount_inr) AS revenue,
    COUNT(transaction_id) AS orders
FROM transactions
GROUP BY brand
ORDER BY revenue DESC
LIMIT 10
""")

st.subheader("Top Brands by Revenue")
st.bar_chart(brand.set_index("brand")["revenue"])

st.info("Market leadership concentrated among few dominant brands.")

# -----------------------------
# QUESTION 18 – INVENTORY OPTIMIZATION
# -----------------------------
st.header("Question 18: Inventory Optimization")

inventory = fetch_data("""
SELECT
    category,
    COUNT(transaction_id) AS demand,
    AVG(final_amount_inr) AS avg_price
FROM transactions
GROUP BY category
""")

st.subheader("Category Demand Pattern")
st.bar_chart(inventory.set_index("category")["demand"])

st.success("High-demand categories require tighter inventory turnover cycles.")

# -----------------------------
# QUESTION 19 – PRODUCT RATINGS
# -----------------------------
st.header("Question 19: Product Ratings & Reviews")

ratings = fetch_data("""
SELECT
    product_rating,
    COUNT(*) AS count
FROM transactions
WHERE product_rating IS NOT NULL
GROUP BY product_rating
ORDER BY product_rating
""")

fig, ax = plt.subplots()
ax.bar(ratings.product_rating.astype(str), ratings["count"])
ax.set_title("Product Rating Distribution")
st.pyplot(fig)

st.info("Higher ratings correlate with increased sales volume.")

# ----------------------------------
# QUESTION 20 – NEW PRODUCT LAUNCH PERFORMANCE (DERIVED)
# ----------------------------------
st.header("Question 20: New Product Launch Performance")

launch = fetch_data("""
SELECT
    strftime('%Y', first_sale_date) AS launch_year,
    COUNT(product_id) AS products_launched,
    SUM(total_revenue) AS revenue
FROM (
    SELECT
        t.product_id,
        MIN(t.order_date) AS first_sale_date,
        SUM(t.final_amount_inr) AS total_revenue
    FROM transactions t
    GROUP BY t.product_id
)
GROUP BY launch_year
ORDER BY launch_year
""")

launch = launch.dropna()

st.subheader("Revenue Contribution by Product Launch Year")
st.line_chart(launch.set_index("launch_year")["revenue"])

st.subheader("Number of Products Launched Per Year")
st.bar_chart(launch.set_index("launch_year")["products_launched"])

st.success(
    "Product launch velocity and revenue ramp-up indicate improving launch execution over time."
)