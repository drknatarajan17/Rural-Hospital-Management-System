import streamlit as st

st.set_page_config(
    page_title="Rural Hospital Management System",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Rural Hospital Management System")

st.success("Select a module from the sidebar.")

st.markdown("""
### Hospital Modules

- 👤 Patient Registration
- 👨‍⚕️ Doctor Management
- 📅 Appointment
- 💊 Pharmacy
- 🧪 Laboratory
- 💳 Billing
- 📊 Reports
- 🤖 AI Disease Prediction
""")
