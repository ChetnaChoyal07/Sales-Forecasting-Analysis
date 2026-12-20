
import streamlit as st
import pandas as pd
import plotly.express as px
import joblib

st.set_page_config(
    page_title="Sales Forecasting Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Forecasting and Analysis")
st.write("Interactive Sales Analytics Dashboard")

# Load dataset
df = pd.read_csv("dataset/cleaned_sales_data.csv")
df["Order Date"] = pd.to_datetime(df["Order Date"])

# KPI metrics
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()
total_orders = df["Order ID"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Total Orders", f"{total_orders:,}")

st.divider()

# Category-wise sales
st.subheader("Sales by Category")

category_sales = df.groupby("Category")["Sales"].sum().reset_index()

fig1 = px.bar(
    category_sales,
    x="Category",
    y="Sales",
    color="Category",
    title="Category-wise Sales"
)

st.plotly_chart(fig1, use_container_width=True)

# Region-wise sales
st.subheader("Sales by Region")

region_sales = df.groupby("Region")["Sales"].sum().reset_index()

fig2 = px.pie(
    region_sales,
    names="Region",
    values="Sales",
    title="Regional Sales Distribution"
)

st.plotly_chart(fig2, use_container_width=True)

# Monthly sales trend
st.subheader("Monthly Sales Trend")

monthly_sales = (
    df.groupby(df["Order Date"].dt.to_period("M"))["Sales"]
    .sum()
    .reset_index()
)

monthly_sales["Date"] = monthly_sales["Order Date"].dt.to_timestamp()

fig3 = px.line(
    monthly_sales,
    x="Date",
    y="Sales",
    title="Monthly Sales Trend",
    markers=True
)

st.plotly_chart(fig3, use_container_width=True)

# Forecast results
st.subheader("Future Sales Forecast")

try:
    forecast = pd.read_csv("dataset/future_sales_forecast.csv")
    forecast["Date"] = pd.to_datetime(forecast["Date"])

    fig4 = px.line(
        forecast,
        x="Date",
        y="Predicted_Sales",
        markers=True,
        title="Next 6 Months Sales Forecast"
    )

    st.plotly_chart(fig4, use_container_width=True)

except FileNotFoundError:
    st.warning("Forecast file not found.")

st.success("Dashboard loaded successfully!")
