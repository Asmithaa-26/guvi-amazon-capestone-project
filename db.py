# utils/db.py
import sqlite3
import pandas as pd

def fetch_data(query):
    conn = sqlite3.connect("database/amazon_analytics.db")
    df = pd.read_sql(query, conn)
    conn.close()
    return df
