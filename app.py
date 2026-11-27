
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "output" / "classified_tickets.csv"

st.set_page_config(
    page_title="AI Ticket Triage",
    page_icon="🎫",
    layout="wide"
)

st.title("🎫 AI-Powered Ticket Triage System")
st.caption("Automated customer support ticket classification and prioritization")

if not OUTPUT_FILE.exists():
    st.warning("No classified tickets found. Run batch_processor.py first.")
    st.stop()

df = pd.read_csv(OUTPUT_FILE)

total = len(df)
classified = (df["status"] == "Classified").sum()
review = (df["status"] == "Review Required").sum()
failed = (df["status"] == "Failed").sum()

# Metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Tickets", total)
col2.metric("Classified", classified)
col3.metric("Review Required", review)
col4.metric("Failed", failed)

st.divider()

# Charts
left, right = st.columns(2)

with left:
    st.subheader("Ticket Category Distribution")
    category_data = df["category"].value_counts().reset_index()
    category_data.columns = ["Category", "Count"]

    fig = px.pie(
        category_data,
        names="Category",
        values="Count",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Ticket Priority Distribution")
    priority_data = df["priority"].value_counts().reset_index()
    priority_data.columns = ["Priority", "Count"]

    fig = px.bar(
        priority_data,
        x="Priority",
        y="Count",
        color="Priority",
        text="Count"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Ticket table
st.subheader("Classified Tickets")

search = st.text_input("Search by ticket ID, subject or customer")

filtered = df.copy()

if search:
    mask = (
        filtered["id"].astype(str).str.contains(search, case=False, na=False)
        | filtered["subject"].astype(str).str.contains(search, case=False, na=False)
        | filtered["customer"].astype(str).str.contains(search, case=False, na=False)
    )
    filtered = filtered[mask]

st.dataframe(filtered, use_container_width=True, hide_index=True)

# Download
st.download_button(
    "Download Classified Tickets CSV",
    data=df.to_csv(index=False).encode("utf-8"),
    file_name="classified_tickets.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")
