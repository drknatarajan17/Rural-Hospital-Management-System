import streamlit as st
import pandas as pd
from database import get_connection, create_tables

st.set_page_config(page_title="Appointment Management", layout="wide")
create_tables()

conn = get_connection()

patients = pd.read_sql_query(
    "SELECT patient_id, full_name FROM patients ORDER BY full_name", conn
)
doctors = pd.read_sql_query(
    "SELECT doctor_id, doctor_name FROM doctors ORDER BY doctor_name", conn
)

st.title("📅 Appointment Management")

with st.form("appointment_form", clear_on_submit=True):
    c1, c2 = st.columns(2)

    with c1:
        patient = st.selectbox(
            "Patient",
            patients["full_name"].tolist() if not patients.empty else ["No Patients"],
        )
        doctor = st.selectbox(
            "Doctor",
            doctors["doctor_name"].tolist() if not doctors.empty else ["No Doctors"],
        )
        app_date = st.date_input("Appointment Date")

    with c2:
        app_time = st.selectbox(
            "Time Slot",
            ["09:00 AM","10:00 AM","11:00 AM","12:00 PM",
             "02:00 PM","03:00 PM","04:00 PM","05:00 PM"]
        )
        reason = st.text_area("Reason for Visit")
        status = st.selectbox(
            "Status",
            ["Scheduled", "Completed", "Cancelled"]
        )

    submit = st.form_submit_button("💾 Book Appointment")

if submit:
    if not patients.empty and not doctors.empty:
        conn.execute("""
            INSERT INTO appointments
            (patient_name, doctor_name, appointment_date,
             appointment_time, status)
            VALUES (?,?,?,?,?)
        """, (patient, doctor, str(app_date), app_time, status))
        conn.commit()
        st.success("Appointment booked successfully.")
    else:
        st.error("Please register at least one patient and one doctor first.")

st.divider()
st.subheader("Appointments")

df = pd.read_sql_query(
    "SELECT rowid,* FROM appointments ORDER BY appointment_date DESC",
    conn
)

if not df.empty:
    search = st.text_input("🔍 Search by Patient / Doctor")
    if search:
        df = df[
            df["patient_name"].str.contains(search, case=False, na=False) |
            df["doctor_name"].str.contains(search, case=False, na=False)
        ]

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "⬇ Download Appointments",
        df.to_csv(index=False).encode(),
        "appointments.csv",
        "text/csv",
    )

    st.subheader("Update Status")
    ids = df["appointment_id"].tolist()
    selected = st.selectbox("Appointment ID", ids)
    new_status = st.selectbox(
        "New Status",
        ["Scheduled", "Completed", "Cancelled"]
    )

    if st.button("Update"):
        conn.execute(
            "UPDATE appointments SET status=? WHERE appointment_id=?",
            (new_status, int(selected))
        )
        conn.commit()
        st.success("Status updated.")
        st.rerun()

    st.subheader("Delete Appointment")
    delete_id = st.selectbox("Delete Appointment ID", ids, key="delete")
    if st.button("🗑 Delete Appointment"):
        conn.execute(
            "DELETE FROM appointments WHERE appointment_id=?",
            (int(delete_id),)
        )
        conn.commit()
        st.success("Appointment deleted.")
        st.rerun()
else:
    st.info("No appointments found.")

conn.close()
