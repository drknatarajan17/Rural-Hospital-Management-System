import streamlit as st
import pandas as pd
from database import create_tables, add_patient, get_patients

st.set_page_config(page_title="Patient Registration", layout="wide")

create_tables()

st.title("👤 Patient Registration")

with st.form("patient_form", clear_on_submit=True):
    c1, c2 = st.columns(2)

    with c1:
        full_name = st.text_input("Full Name")
        age = st.number_input("Age", 0, 120, 25)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])
        phone = st.text_input("Phone Number")

    with c2:
        address = st.text_area("Address")
        blood_group = st.selectbox(
            "Blood Group",
            ["A+","A-","B+","B-","AB+","AB-","O+","O-"]
        )
        disease = st.text_input("Primary Complaint / Disease")

    submitted = st.form_submit_button("💾 Register Patient")

if submitted:
    if full_name.strip():
        add_patient(
            full_name,
            int(age),
            gender,
            phone,
            address,
            blood_group,
            disease
        )
        st.success("Patient registered successfully.")
    else:
        st.error("Full Name is required.")

st.divider()

st.subheader("Registered Patients")

records = get_patients()

if records:
    df = pd.DataFrame([dict(r) for r in records])

    search = st.text_input("🔍 Search Patient")

    if search:
        df = df[df["full_name"].str.contains(search, case=False, na=False)]

    st.dataframe(df, use_container_width=True)

    excel = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇ Download Patient Records (CSV)",
        excel,
        "patients.csv",
        "text/csv"
    )
else:
    st.info("No patient records found.")
