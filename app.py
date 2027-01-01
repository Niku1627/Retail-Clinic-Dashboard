import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Retail & Clinic Dashboard", layout="wide")
st.title("Retail & Clinic Dashboard")

@st.cache_data
def load_data():
    retail_df = pd.read_csv('retail_sales_practice.csv')
    clinic_df = pd.read_csv('clinic_final_summary.csv')
    return retail_df, clinic_df

retail_df, clinic_df = load_data()

# --- Sidebar Filters ---
st.sidebar.header("Filter Data")
selected_cities = st.sidebar.multiselect(
"Select Clinic City",
options=clinic_df['city'].unique(),
default=clinic_df['city'].unique()
)
selected_categories = st.sidebar.multiselect(
"Select Retail Category",
options=retail_df['category'].unique(),
default=retail_df['category'].unique()
)

filtered_clinic = clinic_df[clinic_df['city'].isin(selected_cities)]
filtered_retail = retail_df[retail_df['category'].isin(selected_categories)]

# --- Section 1: Clinic Summary ---
st.subheader("Clinic Summary")
col1, col2, col3 = st.columns(3)
col1.metric("Total Appointments", f"{filtered_clinic['total_appts'].sum():,}")
col2.metric("Avg No-Show Rate", f"{filtered_clinic['no_show_rate_pct'].mean():.1f}%")
col3.metric("Avg Utilization", f"{filtered_clinic['utilization_rate_pct'].mean():.1f}%")

st.dataframe(filtered_clinic, use_container_width=True)

c_chart1, c_chart2 = st.columns(2)

with c_chart1:
    fig_clinic_bar = px.bar(
    filtered_clinic.sort_values('total_appts', ascending=False),
    x='clinic_name',
    y='total_appts',
    color='city',
    text_auto=True,
    title="Total Appointments by Clinic"
)
st.plotly_chart(fig_clinic_bar, use_container_width=True)

with c_chart2:
    fig_clinic_scatter = px.scatter(
    filtered_clinic,
    x='median_wait_mins',
    y='no_show_rate_pct',
    color='city',
    size='total_appts',
    hover_data=['clinic_name'],
    title="Clinic Wait Time vs. No-Show Rate"
)
st.plotly_chart(fig_clinic_scatter, use_container_width=True)

# --- Section 2: Retail Summary ---
st.subheader("Retail Sales Summary")
r_col1, r_col2, r_col3 = st.columns(3)
r_col1.metric("Total Sales", f"${filtered_retail['total_sales'].sum():,.2f}")
r_col2.metric("Total Profit", f"${filtered_retail['profit'].sum():,.2f}")
r_col3.metric("Units Sold", f"{filtered_retail['units_sold'].sum():,}")

st.dataframe(filtered_retail.head(10), use_container_width=True)

r_chart1, r_chart2 = st.columns(2)

with r_chart1:
    cat_summary = (
    filtered_retail.groupby('category', as_index=False)[['total_sales', 'profit']]
    .sum()
    .sort_values('total_sales', ascending=False)
)
fig_retail_bar = px.bar(
cat_summary,
x='category',
y=['total_sales', 'profit'],
barmode='group',
text_auto='.2s',
title="Total Sales & Profit by Category"
)
st.plotly_chart(fig_retail_bar, use_container_width=True)

with r_chart2:
    fig_retail_scatter = px.scatter(
    filtered_retail,
    x='units_sold',
    y='total_sales',
    color='category',
    hover_data=['order_id', 'product_name'],
    title="Units Sold vs. Total Sales"
)
st.plotly_chart(fig_retail_scatter, use_container_width=True)
