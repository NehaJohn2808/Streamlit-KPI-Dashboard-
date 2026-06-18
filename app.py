import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="Business KPI Dashboard",
    page_icon="📊",
    layout="wide"
)

# Dashboard Title
st.title("📊 Business KPI Dashboard")
st.markdown("Analyze Sales, Profit, Orders and Trends")

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("salesdata.csv")
    df.columns = df.columns.str.strip()  # Remove extra spaces
    return df

try:
    df = load_data()

    # Convert Date column
    df["Date"] = pd.to_datetime(df["Date"])

    # Sidebar Filters
    st.sidebar.header("🔍 Filters")

    selected_regions = st.sidebar.multiselect(
        "Select Region",
        options=df["Region"].unique(),
        default=df["Region"].unique()
    )

    selected_categories = st.sidebar.multiselect(
        "Select Category",
        options=df["Category"].unique(),
        default=df["Category"].unique()
    )

    # Apply Filters
    filtered_df = df[
        (df["Region"].isin(selected_regions)) &
        (df["Category"].isin(selected_categories))
    ]

    # KPI Calculations
    total_sales = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    total_orders = filtered_df["Order_ID"].nunique()
    avg_sales = filtered_df["Sales"].mean()

    # KPI Cards
    st.subheader("📌 Key Performance Indicators")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("💰 Total Sales", f"₹{total_sales:,.0f}")
    col2.metric("📈 Total Profit", f"₹{total_profit:,.0f}")
    col3.metric("🛒 Total Orders", total_orders)
    col4.metric("📊 Avg Sales", f"₹{avg_sales:,.0f}")

    st.divider()

    # Charts Row 1
    col1, col2 = st.columns(2)

    with col1:
        sales_region = (
            filtered_df.groupby("Region")["Sales"]
            .sum()
            .reset_index()
        )

        fig1 = px.bar(
            sales_region,
            x="Region",
            y="Sales",
            title="Sales by Region",
            text_auto=True
        )

        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        profit_category = (
            filtered_df.groupby("Category")["Profit"]
            .sum()
            .reset_index()
        )

        fig2 = px.pie(
            profit_category,
            names="Category",
            values="Profit",
            title="Profit Distribution by Category"
        )

        st.plotly_chart(fig2, use_container_width=True)

    # Monthly Sales Trend
    st.subheader("📈 Monthly Sales Trend")

    monthly_sales = (
        filtered_df.groupby(filtered_df["Date"].dt.to_period("M"))["Sales"]
        .sum()
        .reset_index()
    )

    monthly_sales["Date"] = monthly_sales["Date"].astype(str)

    fig3 = px.line(
        monthly_sales,
        x="Date",
        y="Sales",
        markers=True,
        title="Monthly Sales Trend"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # Data Table
    st.subheader("📋 Filtered Data")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    # Download Report
    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download CSV Report",
        data=csv,
        file_name="kpi_report.csv",
        mime="text/csv"
    )

except FileNotFoundError:
    st.error("❌ salesdata.csv file not found in project folder.")

except Exception as e:
    st.error(f"❌ Error: {e}")