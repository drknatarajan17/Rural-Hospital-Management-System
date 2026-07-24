import streamlit as st
import pandas as pd
from datetime import date
from database import get_connection, create_tables

st.set_page_config(page_title="Laboratory", layout="wide")
create_tables()

conn = get_connection()

patients = pd.read_sql_query(
    "SELECT full_name FROM patients ORDER BY full_name", conn
)

st.title("🧪 Laboratory Management")

TESTS = [
    "Complete Blood Count (CBC)",
    "Blood Sugar",
    "Lipid Profile",
    "Liver Function Test",
    "Kidney Function Test",
    "Urine Analysis",
    "ECG",
    "X-Ray",
    "COVID-19",
    "Other"
]

with st.form("lab_form", clear_on_submit=True):
    c1, c2 = st.columns(2)

    with c1:
        patient = st.selectbox(
            "Patient",
            patients["full_name"].tolist() if not patients.empty else ["No Patients"]
        )
        test_name = st.selectbox("Test Name", TESTS)
        report_date = st.date_input("Report Date", value=date.today())

    with c2:
        result = st.text_area("Test Result")
        remarks = st.text_area("Remarks")

    submit = st.form_submit_button("💾 Save Laboratory Report")

if submit:
    if not patients.empty:
        conn.execute(
            """INSERT INTO laboratory
               (patient_name,test_name,result,report_date)
               VALUES (?,?,?,?)""",
            (patient, test_name, result + "\nRemarks: " + remarks, str(report_date))
        )
        conn.commit()
        st.success("Laboratory report saved successfully.")
    else:
        st.error("Please register a patient first.")

st.divider()

df = pd.read_sql_query(
    "SELECT * FROM laboratory ORDER BY report_date DESC", conn
)

c1, c2 = st.columns(2)
c1.metric("Total Laboratory Tests", len(df))
c2.metric("Today's Reports", len(df[df["report_date"] == str(date.today())]) if not df.empty else 0)

st.subheader("Laboratory Reports")

if not df.empty:
    search = st.text_input("🔍 Search by Patient or Test")

    if search:
        df = df[
            df["patient_name"].str.contains(search, case=False, na=False) |
            df["test_name"].str.contains(search, case=False, na=False)
        ]

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "⬇ Download Laboratory Reports",
        df.to_csv(index=False).encode("utf-8"),
        "laboratory_reports.csv",
        "text/csv"
    )

    st.subheader("Update Result")

    report_id = st.selectbox("Report ID", df["test_id"])
    new_result = st.text_area("Updated Result")

    if st.button("Update Report"):
        conn.execute(
            "UPDATE laboratory SET result=? WHERE test_id=?",
            (new_result, int(report_id))
        )
        conn.commit()
        st.success("Report updated successfully.")
        st.rerun()

    st.subheader("Delete Report")

    delete_id = st.selectbox("Delete Report ID", df["test_id"], key="delete")

    if st.button("🗑 Delete Report"):
        conn.execute("DELETE FROM laboratory WHERE test_id=?", (int(delete_id),))
        conn.commit()
        st.success("Report deleted successfully.")
        st.rerun()
else:
    st.info("No laboratory reports found.")

conn.close()
