import streamlit as st
import pandas as pd
import plotly.express as px
from data_fetcher import load_data
from transform import transform_category_data, transform_manufacturer_data

# ---- Page config and styling ----
st.set_page_config(
    page_title="Vahan Vehicle Registration Dashboard",
    page_icon="🚗",
    layout="wide",
)

st.markdown(
    """
    <style>
        .main .block-container {padding-top: 1.5rem;}
        h1, h2, h3 {margin-bottom: 0.2em;}
        .metric { font-weight: 600;}
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.markdown("VAHAN VEHICLE REGISTRATION DASHBOARD")
st.markdown(
    """
    Gain key insights into India's vehicle market.
    Track growth and trends by category and manufacturer, powered by [Vahan portal](https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml) data.
    """
)

# Load and transform data
@st.cache_data
def get_data():
    category_df, manufacturer_df = load_data()
    return category_df, manufacturer_df

try:
    category_df, manufacturer_df = get_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

category_df = transform_category_data(category_df)
manufacturer_df = transform_manufacturer_data(manufacturer_df)
category_df['month'] = pd.to_datetime(category_df['month'])
manufacturer_df['month'] = pd.to_datetime(manufacturer_df['month'])

# Sidebar filters 
st.sidebar.header("Filter Data")
min_date = category_df['month'].min().date()
max_date = category_df['month'].max().date()
start_date = st.sidebar.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
end_date = st.sidebar.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date)
start_date, end_date = pd.Timestamp(start_date), pd.Timestamp(end_date)

# Filter by date
category_filtered = category_df[(category_df["month"] >= start_date) & (category_df["month"] <= end_date)].copy()
manufacturer_filtered = manufacturer_df[(manufacturer_df["month"] >= start_date) & (manufacturer_df["month"] <= end_date)].copy()

cat_options = category_filtered['vehicle_category'].unique().tolist()
selected_categories = st.sidebar.multiselect(
    "Vehicle Category", options=cat_options, default=cat_options, help="Select categories to focus on"
)

mfr_options = manufacturer_filtered['manufacturer'].value_counts().index.tolist()
top10 = mfr_options[:10]
selected_manufacturers = st.sidebar.multiselect(
    "Manufacturer", options=mfr_options, default=top10, help="Select manufacturers of interest"
)

if selected_categories:
    category_filtered = category_filtered[category_filtered["vehicle_category"].isin(selected_categories)]
if selected_manufacturers:
    manufacturer_filtered = manufacturer_filtered[manufacturer_filtered["manufacturer"].isin(selected_manufacturers)]

# Metrics Section
st.markdown("Market Snapshot (Latest Month)")
latest_month = category_filtered["month"].max()
latest_data = category_filtered[category_filtered["month"] == latest_month]
total_registrations = latest_data["registrations"].sum()
latest_yoy = latest_data["yoy_growth"].mean()
latest_qoq = latest_data["qoq_growth"].mean()
col1, col2, col3 = st.columns(3)
col1.metric("Total Registrations", f"{total_registrations:,.0f}", help="Registrations in the latest month")
col2.metric("YoY Growth", f"{latest_yoy:.1f}%" if not pd.isna(latest_yoy) else "N/A", delta_color="off")
col3.metric("QoQ Growth", f"{latest_qoq:.1f}%" if not pd.isna(latest_qoq) else "N/A", delta_color="off")

st.markdown(
    f"<span style='color:gray'>**Month shown:** {latest_month.strftime('%B %Y')}</span>",
    unsafe_allow_html=True,
)

#Charts Section
st.markdown("---")
st.markdown("Registration Trends Over Time")
st.info(
    "Use filters to zoom in on segments or time frames. Hover charts for details."
)

# Total registrations by month
with st.expander("Total Registrations Over Time", expanded=True):
    total_by_month = category_filtered.groupby("month")["registrations"].sum().reset_index()
    fig_total = px.area(
        total_by_month, x="month", y="registrations",
        labels={"registrations": "Total Registrations", "month": "Month"},
        title="Total Vehicle Registrations (All Selected Categories)"
    )
    fig_total.update_traces(line_color="#1e90ff", fillcolor="rgba(30,144,255,0.2)")
    fig_total.update_layout(xaxis_title="", yaxis_title="Registrations", hovermode="x unified")
    st.plotly_chart(fig_total, use_container_width=True)

with st.expander("Categories Breakdown", expanded=True):
    fig_categories = px.line(
        category_filtered,
        x="month", y="registrations", color="vehicle_category",
        labels={"registrations": "Registrations", "month": "Month", "vehicle_category": "Category"},
        title="Vehicle Registrations by Category"
    )
    fig_categories.update_layout(hovermode='x unified')
    st.plotly_chart(fig_categories, use_container_width=True)

# Top manufacturers
with st.expander(f"Top Manufacturers — {latest_month.strftime('%B %Y')}", expanded=True):
    latest_manufacturer_data = manufacturer_filtered[manufacturer_filtered["month"] == latest_month]
    top_manufacturers = latest_manufacturer_data.groupby("manufacturer")["registrations"].sum().reset_index()
    top_manufacturers = top_manufacturers.sort_values("registrations", ascending=False).head(10)
    fig_top_manufacturers = px.bar(
        top_manufacturers, x="manufacturer", y="registrations",
        color="registrations", color_continuous_scale="blues",
        title="Top 10 Manufacturers by Registrations"
    )
    fig_top_manufacturers.update_layout(xaxis_title="Manufacturer", yaxis_title="Registrations")
    st.plotly_chart(fig_top_manufacturers, use_container_width=True)

# Manufacturer growth analysis tabs 
st.markdown("---")
st.markdown("Manufacturer Growth Analysis")
tabs = st.tabs(["YoY Growth %", "QoQ Growth %", "Absolute Registrations"])

with tabs[0]:
    st.markdown("**Year-over-Year Growth %** — spot momentum leaders and laggards.")
    yoy_data = manufacturer_filtered.dropna(subset=["yoy_growth"])
    if not yoy_data.empty:
        fig_yoy = px.line(
            yoy_data,
            x="month", y="yoy_growth", color="manufacturer",
            labels={"yoy_growth": "YoY Growth %", "month": "Month"},
            title="Manufacturer Year-over-Year Growth (%)"
        )
        fig_yoy.update_layout(hovermode='x unified')
        st.plotly_chart(fig_yoy, use_container_width=True)
    else:
        st.info("No YoY growth data for your current filters.")

with tabs[1]:
    st.markdown("**Quarter-over-Quarter Growth %** — shows short-term shifts.")
    qoq_data = manufacturer_filtered.dropna(subset=["qoq_growth"])
    if not qoq_data.empty:
        fig_qoq = px.line(
            qoq_data,
            x="month", y="qoq_growth", color="manufacturer",
            labels={"qoq_growth": "QoQ Growth %", "month": "Month"},
            title="Manufacturer Quarter-over-Quarter Growth (%)"
        )
        fig_qoq.update_layout(hovermode='x unified')
        st.plotly_chart(fig_qoq, use_container_width=True)
    else:
        st.info("No QoQ growth data for your current filters.")

with tabs[2]:
    st.markdown("**Absolute Registrations** by manufacturer over time.")
    fig_absolute = px.line(
        manufacturer_filtered,
        x="month", y="registrations", color="manufacturer",
        labels={"registrations": "Registrations", "month": "Month"},
        title="Manufacturer Absolute Registrations"
    )
    fig_absolute.update_layout(hovermode='x unified')
    st.plotly_chart(fig_absolute, use_container_width=True)

# Data Table section 
st.markdown("---")
with st.expander("View Data Table"):
    st.dataframe(
        category_filtered.sort_values("month", ascending=False).reset_index(drop=True),
        use_container_width=True,
        hide_index=True,
        height=400,
    )

# Investor Insights Panel 
with st.expander("Key Investor Insights", expanded=False):
    st.markdown(
        """
        - **Growth Segments:** Identify categories and manufacturers with the strongest YoY/QoQ performance using the tabs above.
        - **Cyclical Trends:** Use the overall trends chart to spot seasonal patterns or policy-driven spikes/drops.
        - **Emerging Players:** Look for manufacturers showing sustained outperformance across multiple quarters.
        - **Market Share Shifts:** Bar chart reveals market leaders and movers in the latest period.
        """
    )

# Methods/Help Panel 
with st.expander("Data & Usage Notes", expanded=False):
    st.markdown(
        """
        - **Data Source:** [Vahan Dashboard](https://vahan.parivahan.gov.in/vahan4dashboard/vahan/view/reportview.xhtml)
        - **Scraped and cleaned for this dashboard** using Python.
        - **Coverage:** Includes only those Indian states/UTs and RTOs actively reporting to Vahan.
        - Some months or brands may occasionally have missing data due to reporting lags or portal restrictions.
        - For more details, view the README on [GitHub](https://github.com/your_repo).
        """
    )

# Footer 
st.markdown("---")
st.markdown(
    "<span style='font-size:1.1em;'>Made by Abhijith S Pillai | +91 9656512354 | abhijith.socials@gmail.com",
    unsafe_allow_html=True,
)
