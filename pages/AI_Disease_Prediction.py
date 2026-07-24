import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="AI Disease Prediction", layout="wide")

st.title("🤖 AI Disease Prediction")
st.caption("Educational demo using symptom-based scoring. Not for clinical diagnosis.")

DISEASE_RULES = {
    "Common Fever": {"Fever", "Headache", "Fatigue"},
    "Dengue": {"Fever", "Headache", "Joint Pain", "Skin Rash"},
    "Malaria": {"Fever", "Chills", "Sweating"},
    "Typhoid": {"Fever", "Abdominal Pain", "Vomiting"},
    "COVID-19": {"Fever", "Cough", "Breathing Difficulty"},
    "Diabetes": {"Frequent Urination", "Excessive Thirst", "Fatigue"},
    "Hypertension": {"Headache", "Dizziness"},
    "Heart Disease": {"Chest Pain", "Breathing Difficulty", "Fatigue"},
}

DOCTORS = {
    "Common Fever":"General Physician",
    "Dengue":"General Physician",
    "Malaria":"General Physician",
    "Typhoid":"General Physician",
    "COVID-19":"Pulmonologist",
    "Diabetes":"Diabetologist",
    "Hypertension":"Cardiologist",
    "Heart Disease":"Cardiologist"
}

SYMPTOMS = sorted({
    s for vals in DISEASE_RULES.values() for s in vals
})

selected = st.multiselect("Select Symptoms", SYMPTOMS)

age = st.number_input("Age",0,120,30)
gender = st.selectbox("Gender",["Male","Female","Other"])

if st.button("🔍 Predict Disease"):
    if not selected:
        st.warning("Please select at least one symptom.")
    else:
        scores=[]
        for disease, rule in DISEASE_RULES.items():
            match=len(rule.intersection(selected))
            confidence=round(match/len(rule)*100,1)
            scores.append((disease,confidence))
        scores.sort(key=lambda x:x[1], reverse=True)
        top=scores[0]

        st.success(f"Most Likely Condition: **{top[0]}**")
        st.metric("Confidence Score", f"{top[1]} %")

        st.info(f"Recommended Department: {DOCTORS[top[0]]}")

        st.subheader("Basic Recommendations")
        st.write("""
- Drink adequate fluids.
- Take sufficient rest.
- Visit the recommended specialist.
- Seek emergency care if symptoms worsen.
""")

        df=pd.DataFrame(scores, columns=["Disease","Confidence (%)"])
        st.subheader("Prediction Ranking")
        st.dataframe(df, use_container_width=True)

        st.download_button(
            "⬇ Download Prediction Report",
            df.to_csv(index=False).encode("utf-8"),
            "prediction_report.csv",
            "text/csv"
        )

st.divider()
st.warning("This module is intended only for educational and demonstration purposes. It is not a substitute for professional medical diagnosis or treatment.")
