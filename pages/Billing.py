import streamlit as st
import pandas as pd
from database import get_connection, create_tables

st.set_page_config(page_title="Billing", layout="wide")
create_tables()

conn = get_connection()

patients = pd.read_sql_query(
    "SELECT full_name FROM patients ORDER BY full_name", conn
)

st.title("💳 Billing Management")

with st.form("billing_form", clear_on_submit=True):
    patient = st.selectbox(
        "Patient",
        patients["full_name"].tolist() if not patients.empty else ["No Patients"]
    )

    c1, c2 = st.columns(2)

    with c1:
        consultation_fee = st.number_input("Consultation Fee (₹)", 0.0, value=300.0)
        lab_fee = st.number_input("Laboratory Fee (₹)", 0.0, value=0.0)

    with c2:
        medicine_fee = st.number_input("Medicine Fee (₹)", 0.0, value=0.0)
        room_fee = st.number_input("Room/Bed Charges (₹)", 0.0, value=0.0)

    payment_status = st.selectbox("Payment Status", ["Paid", "Pending"])

    total = consultation_fee + lab_fee + medicine_fee + room_fee

    st.info(f"### Total Bill: ₹ {total:,.2f}")

    submit = st.form_submit_button("💾 Generate Bill")

if submit:
    if not patients.empty:
        conn.execute(
            """INSERT INTO billing
            (patient_name, consultation_fee, lab_fee,
             medicine_fee, total_amount, payment_status)
            VALUES (?,?,?,?,?,?)""",
            (
                patient,
                consultation_fee,
                lab_fee,
                medicine_fee + room_fee,
                total,
                payment_status,
            ),
        )
        conn.commit()
        st.success("Bill generated successfully.")
    else:
        st.error("Please register a patient first.")

st.divider()

df = pd.read_sql_query(
    "SELECT * FROM billing ORDER BY bill_id DESC", conn
)

c1, c2, c3 = st.columns(3)

c1.metric("Total Bills", len(df))
c2.metric(
    "Revenue (Paid)",
    f"₹ {df[df.payment_status=='Paid']['total_amount'].sum():,.2f}" if not df.empty else "₹ 0.00"
)
c3.metric(
    "Pending Bills",
    len(df[df.payment_status=="Pending"]) if not df.empty else 0
)

st.subheader("Billing Records")

if not df.empty:
    search = st.text_input("🔍 Search Patient")

    if search:
        df = df[df["patient_name"].str.contains(search, case=False, na=False)]

    st.dataframe(df, use_container_width=True)

    st.download_button(
        "⬇ Download Billing Records",
        df.to_csv(index=False).encode("utf-8"),
        "billing_records.csv",
        "text/csv",
    )

    st.subheader("Update Payment Status")

    bill_id = st.selectbox("Bill ID", df["bill_id"])
    status = st.selectbox("Status", ["Paid", "Pending"])

    if st.button("Update Status"):
        conn.execute(
            "UPDATE billing SET payment_status=? WHERE bill_id=?",
            (status, int(bill_id))
        )
        conn.commit()
        st.success("Payment status updated.")
        st.rerun()

    st.subheader("Delete Bill")

    delete_id = st.selectbox("Delete Bill ID", df["bill_id"], key="delete")

    if st.button("🗑 Delete Bill"):
        conn.execute("DELETE FROM billing WHERE bill_id=?", (int(delete_id),))
        conn.commit()
        st.success("Bill deleted successfully.")
        st.rerun()
else:
    st.info("No billing records found.")

conn.close()
