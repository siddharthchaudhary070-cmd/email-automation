import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

DB_PATH = "emails.db"

st.set_page_config(page_title="Email Automation Dashboard", layout="wide")
st.title("📧 Email Automation Dashboard")

@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM emails ORDER BY processed_at DESC", conn)
    conn.close()
    return df

# Load the stored emails
data = load_data()

if data.empty:
    st.warning("No emails found in the database. Run email_reader.py first.")
else:
    # Sidebar filters
    st.sidebar.header("Filters")
    selected_category = st.sidebar.selectbox(
        "Select Category", ["All"] + sorted(data["category"].unique().tolist())
    )

    if selected_category != "All":
        data = data[data["category"] == selected_category]

    # Stats section
    st.subheader("📊 Email Category Distribution")
    category_counts = data["category"].value_counts().reset_index()
    category_counts.columns = ["Category", "Count"]
    st.bar_chart(category_counts.set_index("Category"))

    # Show table
    st.subheader("📋 Stored Emails")
    st.dataframe(data[["sender", "subject", "category", "score", "processed_at"]])
