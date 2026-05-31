import streamlit as st
import re
from datetime import date, datetime
from database import init_db, get_session, Patient
from ai_helper import get_health_remarks

# --- Init database ---
init_db()

st.set_page_config(page_title="MIRA Health Predictor", page_icon="🏥", layout="wide")
st.title("🏥 MIRA — Medical Intelligence Robotic Automation")
st.caption("Health prediction based on patient blood test results")

# --- Tabs ---
tab1, tab2, tab3 = st.tabs(["➕ Add Patient", "📋 View / Edit / Delete", "ℹ️ About"])

# ===================== TAB 1: ADD =====================
with tab1:
    st.subheader("Add New Patient")
    with st.form("add_form"):
        col1, col2 = st.columns(2)
        with col1:
            name  = st.text_input("Full Name")
            dob   = st.date_input("Date of Birth",
                                  min_value=date(1900, 1, 1),
                                  max_value=date.today())
            email = st.text_input("Email Address")
        with col2:
            glucose     = st.number_input("Glucose (mg/dL)",     min_value=0.0, step=0.1, format="%.1f")
            haemoglobin = st.number_input("Haemoglobin (g/dL)",  min_value=0.0, step=0.1, format="%.1f")
            cholesterol = st.number_input("Cholesterol (mg/dL)", min_value=0.0, step=0.1, format="%.1f")

        submitted = st.form_submit_button("💾 Save & Predict", use_container_width=True)

    if submitted:
        errors = []
        if not name.strip():
            errors.append("Full name is required.")
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            errors.append("Invalid email address.")
        if datetime.strptime(str(dob), "%Y-%m-%d").date() >= date.today():
            errors.append("Date of birth cannot be today or a future date.")
        if glucose <= 0:
            errors.append("Glucose must be greater than 0.")
        if haemoglobin <= 0:
            errors.append("Haemoglobin must be greater than 0.")
        if cholesterol <= 0:
            errors.append("Cholesterol must be greater than 0.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            with st.spinner("🤖 Running health prediction..."):
                remarks = get_health_remarks(glucose, haemoglobin, cholesterol)
            session = get_session()
            patient = Patient(
                full_name=name,
                date_of_birth=str(dob),
                email=email,
                glucose=glucose,
                haemoglobin=haemoglobin,
                cholesterol=cholesterol,
                remarks=remarks
            )
            session.add(patient)
            session.commit()
            session.close()
            st.success("✅ Patient saved successfully!")
            st.info(f"**🤖 AI Prediction:** {remarks}")

# ===================== TAB 2: VIEW / EDIT / DELETE =====================
with tab2:
    st.subheader("All Patients")

    session = get_session()
    patients = session.query(Patient).all()
    session.close()

    if not patients:
        st.info("No patients found. Add one in the 'Add Patient' tab.")
    else:
        st.write(f"**Total records: {len(patients)}**")
        st.divider()

        for p in patients:
            with st.expander(f"🧑 {p.full_name}  |  {p.email}  |  DOB: {p.date_of_birth}"):

                # Display current values
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Glucose", f"{p.glucose} mg/dL")
                with col2:
                    st.metric("Haemoglobin", f"{p.haemoglobin} g/dL")
                with col3:
                    st.metric("Cholesterol", f"{p.cholesterol} mg/dL")

                st.info(f"**🤖 Remarks:** {p.remarks}")
                st.divider()

                # Edit form
                with st.form(f"edit_{p.id}"):
                    st.markdown("**✏️ Edit this record:**")
                    ec1, ec2 = st.columns(2)
                    with ec1:
                        e_name  = st.text_input("Full Name",               value=p.full_name,      key=f"n{p.id}")
                        e_dob   = st.text_input("Date of Birth (YYYY-MM-DD)", value=p.date_of_birth, key=f"d{p.id}")
                        e_email = st.text_input("Email",                   value=p.email,          key=f"e{p.id}")
                    with ec2:
                        e_glu = st.number_input("Glucose",     value=float(p.glucose),      key=f"g{p.id}", step=0.1, format="%.1f")
                        e_hgb = st.number_input("Haemoglobin", value=float(p.haemoglobin),  key=f"h{p.id}", step=0.1, format="%.1f")
                        e_cho = st.number_input("Cholesterol", value=float(p.cholesterol),  key=f"c{p.id}", step=0.1, format="%.1f")

                    update_btn = st.form_submit_button("🔄 Update & Re-predict", use_container_width=True)

                if update_btn:
                    update_errors = []
                    if not e_name.strip():
                        update_errors.append("Full name is required.")
                    if not re.match(r"[^@]+@[^@]+\.[^@]+", e_email):
                        update_errors.append("Invalid email.")
                    try:
                        dob_check = datetime.strptime(e_dob, "%Y-%m-%d").date()
                        if dob_check >= date.today():
                            update_errors.append("DOB cannot be today or a future date.")
                    except ValueError:
                        update_errors.append("Invalid date format. Use YYYY-MM-DD.")

                    if update_errors:
                        for e in update_errors:
                            st.error(e)
                    else:
                        with st.spinner("🤖 Re-predicting..."):
                            new_remarks = get_health_remarks(e_glu, e_hgb, e_cho)
                        session = get_session()
                        patient_db = session.query(Patient).filter_by(id=p.id).first()
                        patient_db.full_name      = e_name
                        patient_db.date_of_birth  = e_dob
                        patient_db.email          = e_email
                        patient_db.glucose        = e_glu
                        patient_db.haemoglobin    = e_hgb
                        patient_db.cholesterol    = e_cho
                        patient_db.remarks        = new_remarks
                        session.commit()
                        session.close()
                        st.success("✅ Record updated!")
                        st.info(f"**🤖 New Prediction:** {new_remarks}")

                # Delete button
                if st.button(f"🗑️ Delete this record", key=f"del{p.id}", type="secondary"):
                    session = get_session()
                    session.query(Patient).filter_by(id=p.id).delete()
                    session.commit()
                    session.close()
                    st.success("🗑️ Deleted successfully!")
                    st.experimental_rerun()

# ===================== TAB 3: ABOUT =====================
with tab3:
    st.subheader("About MIRA")
    st.write("""
    **MIRA – Medical Intelligence Robotic Automation**

    This application collects patient blood test results and uses a custom 
    Machine Learning model (Random Forest Classifier) trained on medical 
    reference ranges to predict possible health conditions.
    """)

    st.markdown("### 🔬 How the prediction works")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        **Input values:**
        - Glucose (mg/dL)
        - Haemoglobin (g/dL)
        - Cholesterol (mg/dL)
        """)
    with col2:
        st.markdown("""
        **Possible predictions:**
        - ✅ Normal
        - ⚠️ Prediabetic
        - 🔴 Diabetic Risk
        - ⚠️ Anaemic
        - 🔴 High Cholesterol Risk
        """)

    st.markdown("### 🛠️ Tech Stack")
    st.markdown("""
    - **Frontend & Backend:** Python + Streamlit
    - **Database:** SQLite via SQLAlchemy
    - **ML Model:** Random Forest Classifier (scikit-learn)
    """)

    st.warning("⚠️ This app is for demonstration purposes only and does not replace professional medical advice.")