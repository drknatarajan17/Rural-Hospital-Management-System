import streamlit as st
import pandas as pd
from database import get_connection, create_tables

st.set_page_config(page_title="Doctor Management", layout="wide")
create_tables()

st.title("👨‍⚕️ Doctor Management")

conn = get_connection()

with st.form("doctor_form", clear_on_submit=True):
    c1, c2 = st.columns(2)

    with c1:
        doctor_name = st.text_input("Doctor Name")
        specialization = st.selectbox(
            "Specialization",
            [
                "General Medicine",
                "Cardiology",
                "Orthopedics",
                "Pediatrics",
                "Gynecology",
                "ENT",
                "Dermatology",
                "Neurology",
                "Other"
            ]
        )
        phone = st.text_input("Phone Number")

    with c2:
        email = st.text_input("Email")
        availability = st.selectbox(
            "Availability",
            ["Available", "On Leave", "Morning Shift", "Evening Shift"]
        )

    submit = st.form_submit_button("💾 Save Doctor")

if submit:
    if doctor_name.strip():
        conn.execute(
            """
            INSERT INTO doctors
            (doctor_name, specialization, phone, email, availability)
            VALUES (?,?,?,?,?)
            """,
            (doctor_name, specialization, phone, email, availability),
        )
        conn.commit()
        st.success("Doctor added successfully.")
    else:
        st.error("Doctor name is required.")

st.divider()

df = pd.read_sql_query(
    "SELECT * FROM doctors ORDER BY doctor_id DESC",
    conn
)

c1, c2, c3 = st.columns(3)
c1.metric("Total Doctors", len(df))
c2.metric("Specializations", df["specialization"].nunique() if not df.empty else 0)
c3.metric(
    "Available",
    len(df[df["availability"].str.contains("Available", na=False)]) if not df.empty else 0,
)

st.subheader("Doctor Directory")

if not df.empty:
    search = st.text_input("🔍 Search Doctor")

    if search:
        mask = (
            df["doctor_name"].str.contains(search, case=False, na=False)
            | df["specialization"].str.contains(search, case=False, na=False)
        )
        df = df[mask]

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "⬇ Download Doctor List (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        "doctors.csv",
        "text/csv",
    )

    st.subheader("Delete Doctor")
    doctor_ids = df["doctor_id"].tolist()
    selected = st.selectbox("Select Doctor ID", doctor_ids)

    if st.button("🗑 Delete Selected Doctor"):
        conn.execute("DELETE FROM doctors WHERE doctor_id=?", (int(selected),))
        conn.commit()
        st.success("Doctor deleted successfully.")
        st.rerun()
else:
    st.info("No doctor records found.")

conn.close()
