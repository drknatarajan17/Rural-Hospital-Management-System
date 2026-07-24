import streamlit as st
import pandas as pd
from database import get_connection, create_tables

st.set_page_config(page_title="Pharmacy", layout="wide")
create_tables()

conn = get_connection()

st.title("💊 Pharmacy Management")

with st.form("medicine_form", clear_on_submit=True):
    c1, c2 = st.columns(2)

    with c1:
        medicine_name = st.text_input("Medicine Name")
        quantity = st.number_input("Quantity", min_value=0, value=100)
        price = st.number_input("Price (₹)", min_value=0.0, value=10.0)

    with c2:
        expiry = st.date_input("Expiry Date")
        supplier = st.text_input("Supplier (Optional)")

    submit = st.form_submit_button("💾 Add Medicine")

if submit:
    if medicine_name.strip():
        conn.execute(
            """INSERT INTO pharmacy
            (medicine_name, quantity, price, expiry_date)
            VALUES (?,?,?,?)""",
            (medicine_name, int(quantity), float(price), str(expiry)),
        )
        conn.commit()
        st.success("Medicine added successfully.")
    else:
        st.error("Medicine name is required.")

df = pd.read_sql_query(
    "SELECT * FROM pharmacy ORDER BY medicine_name", conn
)

st.divider()

c1, c2, c3 = st.columns(3)
c1.metric("Medicines", len(df))
c2.metric("Total Stock", int(df["quantity"].sum()) if not df.empty else 0)
c3.metric(
    "Low Stock",
    len(df[df["quantity"] < 20]) if not df.empty else 0
)

if not df.empty:
    st.subheader("Medicine Inventory")

    search = st.text_input("🔍 Search Medicine")
    if search:
        df = df[df["medicine_name"].str.contains(search, case=False, na=False)]

    def highlight(row):
        if row["quantity"] < 20:
            return ["background-color:#ffe6e6"] * len(row)
        return [""] * len(row)

    st.dataframe(df.style.apply(highlight, axis=1), use_container_width=True)

    st.download_button(
        "⬇ Download Inventory",
        df.to_csv(index=False).encode("utf-8"),
        "pharmacy_inventory.csv",
        "text/csv"
    )

    st.subheader("Update Stock")

    med = st.selectbox("Medicine", df["medicine_name"])
    qty = st.number_input("New Quantity", 0, 100000, 50)

    if st.button("Update Quantity"):
        conn.execute(
            "UPDATE pharmacy SET quantity=? WHERE medicine_name=?",
            (int(qty), med)
        )
        conn.commit()
        st.success("Stock updated.")
        st.rerun()

    st.subheader("Delete Medicine")

    delete = st.selectbox(
        "Select Medicine",
        df["medicine_name"],
        key="delete"
    )

    if st.button("🗑 Delete Medicine"):
        conn.execute(
            "DELETE FROM pharmacy WHERE medicine_name=?",
            (delete,)
        )
        conn.commit()
        st.success("Medicine deleted.")
        st.rerun()

else:
    st.info("No medicines available.")

conn.close()
