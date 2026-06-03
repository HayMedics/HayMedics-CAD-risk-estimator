"""
CAD Risk — Streamlit interface for the heart-disease model.
Run locally:   streamlit run streamlit_app.py
"""
import json
import joblib
import pandas as pd
import streamlit as st
import model_utils  # noqa: F401  (required so the saved model can load)

# ----------------------------------------------------------------------
st.set_page_config(page_title="CAD Risk Estimator", page_icon="❤️", layout="centered")

@st.cache_resource
def load_model():
    model = joblib.load("model.pkl")
    try:
        thr = json.load(open("metadata.json"))["chosen_threshold"]
    except Exception:
        thr = 0.12
    return model, thr

model, THRESHOLD = load_model()

# IMPORTANT label-direction note: in this public CSV, target=1 corresponds to the
# *healthier* group, so clinical CAD risk = 1 - P(model target=1). We correct it here.
def estimate_risk(values: dict):
    raw = float(model.predict_proba(pd.DataFrame([values]))[:, 1][0])
    clinical_risk = 1.0 - raw          # corrected orientation
    return clinical_risk, raw

# ----------------------------------------------------------------------
st.title("❤️ Coronary Artery Disease — Risk Estimator")
st.caption("Educational demo built on the public Cleveland Heart Disease dataset. "
           "**Not a medical device. Do not use for real clinical decisions.**")

with st.expander("ℹ️  How to read this / data caveat"):
    st.markdown(
        "- This tool reports an **estimated probability of significant coronary artery disease** "
        "(≥50% stenosis).\n"
        "- The public dataset has a known quirk: its `target=1` label actually marks the "
        "*healthier* group, so the displayed risk is computed as `1 − model output` to read in "
        "the clinically correct direction.\n"
        "- It is a learning project, trained on 302 historical patients from a single hospital "
        "in 1988. Treat every number as a demonstration, not advice."
    )

st.subheader("Patient inputs")
c1, c2 = st.columns(2)

with c1:
    age = st.slider("Age (years)", 18, 100, 55)
    sex = st.selectbox("Sex", ["Female", "Male"])
    cp = st.selectbox("Chest pain type",
                      ["Typical angina", "Atypical angina", "Non-anginal", "Asymptomatic"])
    trestbps = st.slider("Resting blood pressure (mm Hg)", 80, 220, 130)
    chol = st.slider("Serum cholesterol (mg/dL)", 100, 600, 240)
    fbs = st.selectbox("Fasting blood sugar > 120 mg/dL?", ["No", "Yes"])
    restecg = st.selectbox("Resting ECG",
                           ["Normal", "ST-T abnormality", "Left ventricular hypertrophy"])

with c2:
    thalach = st.slider("Max heart rate achieved (bpm)", 60, 220, 150)
    exang = st.selectbox("Exercise-induced angina?", ["No", "Yes"])
    oldpeak = st.slider("ST depression (oldpeak, mm)", 0.0, 6.5, 1.0, step=0.1)
    slope = st.selectbox("Slope of peak ST segment",
                         ["Downsloping", "Flat", "Upsloping"])
    ca = st.selectbox("Major vessels coloured (0–3)", [0, 1, 2, 3])
    thal = st.selectbox("Thalassemia scan",
                        ["Fixed defect", "Normal", "Reversible defect"])

# map friendly labels -> model codes
values = {
    "age": age,
    "sex": 1 if sex == "Male" else 0,
    "cp": ["Typical angina", "Atypical angina", "Non-anginal", "Asymptomatic"].index(cp),
    "trestbps": float(trestbps),
    "chol": float(chol),
    "fbs": 1 if fbs == "Yes" else 0,
    "restecg": ["Normal", "ST-T abnormality", "Left ventricular hypertrophy"].index(restecg),
    "thalach": float(thalach),
    "exang": 1 if exang == "Yes" else 0,
    "oldpeak": float(oldpeak),
    "slope": ["Downsloping", "Flat", "Upsloping"].index(slope),
    "ca": float(ca),
    "thal": {"Fixed defect": 1, "Normal": 2, "Reversible defect": 3}[thal],
}

st.divider()
if st.button("Estimate risk", type="primary", use_container_width=True):
    risk, raw = estimate_risk(values)
    pct = round(risk * 100, 1)
    left, right = st.columns([1, 1])
    with left:
        st.metric("Estimated CAD risk", f"{pct}%")
    with right:
        st.progress(min(max(risk, 0.0), 1.0))
    if risk >= 0.5:
        st.error(f"🔴 Higher estimated risk ({pct}%). In a real setting this would prompt "
                 f"further cardiac evaluation.")
    elif risk >= 0.2:
        st.warning(f"🟠 Intermediate estimated risk ({pct}%).")
    else:
        st.success(f"🟢 Lower estimated risk ({pct}%).")
    st.caption(f"Raw model output P(target=1) = {raw:.3f}; displayed risk = 1 − raw. "
               f"Educational demo only.")
