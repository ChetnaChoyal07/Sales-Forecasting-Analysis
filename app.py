
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Sales Forecasting Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Forecasting and Analysis Dashboard")
st.markdown("Explore sales performance and future sales predictions.")

# ---------------------------------
# LOAD DATA
# ---------------------------------

BASE_DIR = Path(__file__).resolve().parent

@st.cache_data
def load_data():
    sales = pd.read_csv(BASE_DIR / "cleaned_sales_data.csv")
    forecast = pd.read_csv(BASE_DIR / "future_sales_forecast.csv")

    return sales, forecast

try:
    df, forecast = load_data()
except FileNotFoundError as e:
    st.error(f"Required CSV file not found: {e}")
    st.info("Please keep both CSV files in the same folder as app.py.")
    st.stop()

# ---------------------------------
# DATA PREPARATION
# ---------------------------------

df.columns = df.columns.str.strip()

if "Order Date" in df.columns:
    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce"
    )

if "Sales" not in df.columns:
    st.error("Sales column is missing from cleaned_sales_data.csv")
    st.stop()

# ---------------------------------
# KPI SECTION
# ---------------------------------

st.header("📌 Key Performance Indicators")

col1, col2, col3 = st.columns(3)

total_sales = df["Sales"].sum()

total_profit = (
    df["Profit"].sum()
    if "Profit" in df.columns else 0
)

total_orders = (
    df["Order ID"].nunique()
    if "Order ID" in df.columns else len(df)
)

col1.metric("Total Sales", f"${total_sales:,.2f}")
col2.metric("Total Profit", f"${total_profit:,.2f}")
col3.metric("Total Orders", f"{total_orders:,}")

st.divider()

# ---------------------------------
# SALES BY CATEGORY
# ---------------------------------

if "Category" in df.columns:

    st.header("📦 Sales by Category")

    category_sales = (
        df.groupby("Category", as_index=False)["Sales"]
        .sum()
    )

    fig = px.bar(
        category_sales,
        x="Category",
        y="Sales",
        color="Category",
        title="Total Sales by Category",
        text_auto=".2s"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------
# SALES BY REGION
# ---------------------------------

if "Region" in df.columns:

    st.header("🌍 Sales by Region")

    region_sales = (
        df.groupby("Region", as_index=False)["Sales"]
        .sum()
    )

    fig = px.pie(
        region_sales,
        names="Region",
        values="Sales",
        title="Sales Distribution by Region",
        hole=0.35
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------------------------
# MONTHLY SALES TREND
# ---------------------------------

st.header("📈 Monthly Sales Trend")

if "Order Date" in df.columns:

    monthly_sales = (
        df.dropna(subset=["Order Date"])
        .set_index("Order Date")
        .resample("ME")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.line(
        monthly_sales,
        x="Order Date",
        y="Sales",
        title="Monthly Sales Trend",
        markers=True
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("Order Date column is not available.")

# ---------------------------------
# FUTURE SALES FORECAST
# ---------------------------------

st.header("🔮 Future Sales Forecast")

forecast.columns = forecast.columns.str.strip()

if not forecast.empty:

    date_column = next(
        (c for c in forecast.columns
         if "date" in c.lower() or "month" in c.lower()),
        None
    )

    sales_column = next(
        (c for c in forecast.columns
         if "sales" in c.lower() or "forecast" in c.lower()
         and c != date_column),
        None
    )

    if date_column and sales_column:

        forecast[date_column] = pd.to_datetime(
            forecast[date_column], errors="coerce"
        )

        forecast[sales_column] = pd.to_numeric(
            forecast[sales_column], errors="coerce"
        )

        forecast = forecast.dropna(
            subset=[date_column, sales_column]
        )

        fig = px.line(
            forecast,
            x=date_column,
            y=sales_column,
            title="Future 6-Month Sales Forecast",
            markers=True
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Forecast Data")
        st.dataframe(forecast, use_container_width=True)

    else:
        st.warning(
            "Could not identify date and forecast sales columns. "
            "Please check future_sales_forecast.csv."
        )

else:
    st.warning("Forecast dataset is empty.")

# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.markdown(
    "### Sales Forecasting and Analysis Project"
)

st.caption("Developed using Python, Pandas, Plotly and Streamlit.")

