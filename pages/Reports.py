import streamlit as st
import pandas as pd
import plotly.express as px
from database import get_connection, create_tables

st.set_page_config(page_title="Hospital Reports", layout="wide")
create_tables()

conn = get_connection()

patients = pd.read_sql_query("SELECT * FROM patients", conn)
doctors = pd.read_sql_query("SELECT * FROM doctors", conn)
appointments = pd.read_sql_query("SELECT * FROM appointments", conn)
pharmacy = pd.read_sql_query("SELECT * FROM pharmacy", conn)
laboratory = pd.read_sql_query("SELECT * FROM laboratory", conn)
billing = pd.read_sql_query("SELECT * FROM billing", conn)

st.title("📊 Hospital Reports & Analytics Dashboard")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Patients", len(patients))
c2.metric("Doctors", len(doctors))
c3.metric("Appointments", len(appointments))
revenue = billing["total_amount"].sum() if not billing.empty else 0
c4.metric("Revenue", f"₹ {revenue:,.2f}")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Appointments by Status")
    if not appointments.empty:
        fig = px.pie(
            appointments,
            names="status",
            title="Appointment Status Distribution"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No appointment data available.")

with col2:
    st.subheader("Revenue by Payment Status")
    if not billing.empty:
        revenue_df = billing.groupby("payment_status", as_index=False)["total_amount"].sum()
        fig = px.bar(
            revenue_df,
            x="payment_status",
            y="total_amount",
            title="Revenue"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No billing data available.")

col3, col4 = st.columns(2)

with col3:
    st.subheader("Medicine Stock")
    if not pharmacy.empty:
        fig = px.bar(
            pharmacy,
            x="medicine_name",
            y="quantity",
            title="Current Medicine Inventory"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No pharmacy data available.")

with col4:
    st.subheader("Laboratory Tests")
    if not laboratory.empty:
        lab = laboratory.groupby("test_name", as_index=False).size()
        fig = px.bar(
            lab,
            x="test_name",
            y="size",
            title="Tests Performed"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No laboratory data available.")

st.divider()
st.subheader("Download Reports")

tabs = st.tabs([
    "Patients",
    "Doctors",
    "Appointments",
    "Pharmacy",
    "Laboratory",
    "Billing"
])

datasets = [patients, doctors, appointments, pharmacy, laboratory, billing]

for tab, name, df in zip(
    tabs,
    ["patients", "doctors", "appointments", "pharmacy", "laboratory", "billing"],
    datasets
):
    with tab:
        if df.empty:
            st.info("No records found.")
        else:
            st.dataframe(df, use_container_width=True)
            st.download_button(
                f"Download {name.title()} CSV",
                df.to_csv(index=False).encode("utf-8"),
                f"{name}.csv",
                "text/csv",
                key=name
            )

conn.close()
