"""
Streamlit front-end for the CAD Risk Prediction API.
Save this file as: C:\\Users\\HP\\Downloads\\deploy_azure_cad\\streamlit_app.py
Run with: streamlit run streamlit_app.py
Make sure app.py (the API) is running first on port 8501.
"""

import streamlit as st
import requests
import json

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CAD Risk Predictor",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Dark medical background */
.stApp {
    background: linear-gradient(135deg, #0a0f1e 0%, #0d1b2a 50%, #0a1628 100%);
    color: #e8edf5;
}

/* Header banner */
.hero {
    background: linear-gradient(90deg, #c0392b 0%, #e74c3c 50%, #c0392b 100%);
    border-radius: 16px;
    padding: 32px 40px;
    margin-bottom: 28px;
    box-shadow: 0 8px 32px rgba(231,76,60,0.3);
}
.hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 2.6rem;
    color: #fff;
    margin: 0 0 6px 0;
    letter-spacing: -0.5px;
}
.hero p {
    color: rgba(255,255,255,0.85);
    font-size: 1.05rem;
    margin: 0;
    font-weight: 300;
}

/* Section labels */
.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #e74c3c;
    margin-bottom: 12px;
    padding-left: 2px;
}

/* Card containers */
.card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 24px;
    margin-bottom: 20px;
    backdrop-filter: blur(10px);
}

/* Result boxes */
.result-high {
    background: linear-gradient(135deg, rgba(192,57,43,0.25), rgba(231,76,60,0.15));
    border: 2px solid #e74c3c;
    border-radius: 16px;
    padding: 32px;
    text-align: center;
    box-shadow: 0 0 40px rgba(231,76,60,0.2);
}
.result-low {
    background: linear-gradient(135deg, rgba(39,174,96,0.2), rgba(46,204,113,0.1));
    border: 2px solid #27ae60;
    border-radius: 16px;
    padding: 32px;
    text-align: center;
    box-shadow: 0 0 40px rgba(39,174,96,0.15);
}
.result-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.4rem;
    margin-bottom: 8px;
}
.prob-number {
    font-family: 'DM Serif Display', serif;
    font-size: 4rem;
    font-weight: 400;
    line-height: 1;
}
.prob-label {
    font-size: 0.85rem;
    opacity: 0.7;
    margin-top: 6px;
    letter-spacing: 1px;
    text-transform: uppercase;
}

/* Risk bar */
.risk-bar-bg {
    background: rgba(255,255,255,0.08);
    border-radius: 99px;
    height: 12px;
    width: 100%;
    margin: 16px 0 6px 0;
    overflow: hidden;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: rgba(10,15,30,0.95) !important;
    border-right: 1px solid rgba(255,255,255,0.07);
}
section[data-testid="stSidebar"] * {
    color: #e8edf5 !important;
}

/* Slider labels */
.stSlider label { color: #a8b8d0 !important; font-size: 0.9rem !important; }

/* Button */
.stButton > button {
    background: linear-gradient(90deg, #c0392b, #e74c3c) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 14px 40px !important;
    font-size: 1.05rem !important;
    font-weight: 600 !important;
    width: 100% !important;
    letter-spacing: 0.5px !important;
    box-shadow: 0 4px 20px rgba(231,76,60,0.4) !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px rgba(231,76,60,0.5) !important;
}

/* Disclaimer */
.disclaimer {
    background: rgba(255,193,7,0.08);
    border-left: 3px solid #f39c12;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    font-size: 0.82rem;
    color: #f0c040;
    margin-top: 20px;
}

/* Info pills */
.pill {
    display: inline-block;
    background: rgba(231,76,60,0.15);
    border: 1px solid rgba(231,76,60,0.3);
    border-radius: 99px;
    padding: 3px 12px;
    font-size: 0.78rem;
    color: #e74c3c;
    margin: 3px;
}

/* Metric row */
.metric-row {
    display: flex;
    gap: 12px;
    margin-top: 20px;
}
.metric-box {
    flex: 1;
    background: rgba(255,255,255,0.05);
    border-radius: 10px;
    padding: 14px;
    text-align: center;
    border: 1px solid rgba(255,255,255,0.07);
}
.metric-val { font-size: 1.4rem; font-weight: 600; color: #e8edf5; }
.metric-lbl { font-size: 0.72rem; color: #7a90aa; text-transform: uppercase; letter-spacing: 1px; margin-top: 2px; }

h2, h3 { color: #e8edf5 !important; }
p { color: #a8b8d0; }
</style>
""", unsafe_allow_html=True)

# ── Hero Header ───────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <h1>🫀 CAD Risk Predictor</h1>
    <p>Coronary Artery Disease probability assessment · Cleveland Heart Disease Model · For research use only</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar — Patient Inputs ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="section-label">Patient Demographics</div>', unsafe_allow_html=True)
    age = st.slider("Age (years)", min_value=18, max_value=100, value=55, step=1)
    sex = st.radio("Sex", options=[0, 1], format_func=lambda x: "Female" if x == 0 else "Male", horizontal=True)

    st.markdown("---")
    st.markdown('<div class="section-label">Symptoms & History</div>', unsafe_allow_html=True)

    cp = st.selectbox("Chest Pain Type", options=[0, 1, 2, 3],
        format_func=lambda x: {0:"Typical Angina", 1:"Atypical Angina",
                                2:"Non-Anginal Pain", 3:"Asymptomatic"}[x])
    exang = st.radio("Exercise-Induced Angina", options=[0, 1],
        format_func=lambda x: "No" if x == 0 else "Yes", horizontal=True)
    fbs = st.radio("Fasting Blood Sugar > 120 mg/dL", options=[0, 1],
        format_func=lambda x: "No" if x == 0 else "Yes", horizontal=True)

    st.markdown("---")
    st.markdown('<div class="section-label">Vitals & Labs</div>', unsafe_allow_html=True)

    trestbps = st.slider("Resting Blood Pressure (mm Hg)", 80, 220, 130, step=1)
    chol = st.slider("Serum Cholesterol (mg/dL)", 100, 600, 240, step=1)
    thalach = st.slider("Max Heart Rate Achieved (bpm)", 60, 220, 150, step=1)

    st.markdown("---")
    st.markdown('<div class="section-label">ECG & Stress Test</div>', unsafe_allow_html=True)

    restecg = st.selectbox("Resting ECG Result", options=[0, 1, 2],
        format_func=lambda x: {0:"Normal", 1:"ST-T Wave Abnormality", 2:"LVH (Estes criteria)"}[x])
    oldpeak = st.slider("ST Depression (mm)", min_value=0.0, max_value=6.0, value=1.0, step=0.1)
    slope = st.selectbox("ST Slope", options=[0, 1, 2],
        format_func=lambda x: {0:"Downsloping ⚠️", 1:"Flat", 2:"Upsloping ✅"}[x])

    st.markdown("---")
    st.markdown('<div class="section-label">Catheterisation Data</div>', unsafe_allow_html=True)

    ca = st.slider("Major Vessels with ≥50% Stenosis (0–3)", 0, 3, 0, step=1)
    thal = st.selectbox("Thalassemia", options=[1, 2, 3],
        format_func=lambda x: {1:"Fixed Defect", 2:"Normal", 3:"Reversible Defect ⚠️"}[x])

    st.markdown("---")
    predict_btn = st.button("🔍 Assess CAD Risk")

# ── Main Panel ────────────────────────────────────────────────────────────────
col1, col2 = st.columns([3, 2], gap="large")

with col1:
    st.markdown('<div class="section-label">Patient Summary</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="card">
        <p style="color:#e8edf5; font-size:1rem; margin-bottom:14px;">
            <b style="color:#e74c3c;">{'Male' if sex==1 else 'Female'}</b>, 
            {age} years old &nbsp;·&nbsp; 
            Chest pain: <b style="color:#e8edf5;">{'Typical Angina' if cp==0 else 'Atypical Angina' if cp==1 else 'Non-Anginal' if cp==2 else 'Asymptomatic'}</b>
        </p>
        <div>
            <span class="pill">BP: {trestbps} mmHg</span>
            <span class="pill">Chol: {chol} mg/dL</span>
            <span class="pill">HR max: {thalach} bpm</span>
            <span class="pill">ST dep: {oldpeak} mm</span>
            <span class="pill">Vessels: {ca}</span>
            <span class="pill">ECG: {'Normal' if restecg==0 else 'Abnormal' if restecg==1 else 'LVH'}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Clinical flags
    flags = []
    if trestbps >= 140:
        flags.append("⚠️ Stage 2 hypertension (BP ≥ 140 mmHg)")
    if chol >= 240:
        flags.append("⚠️ High cholesterol (≥ 240 mg/dL)")
    if oldpeak >= 2.0 and slope == 0 and exang == 1:
        flags.append("🔴 High-risk ETT pattern (oldpeak ≥ 2mm + downslope + exertional angina)")
    if thalach < (220 - age) * 0.85:
        flags.append("⚠️ Chronotropic incompetence (HR < 85% predicted)")
    if ca >= 2:
        flags.append("🔴 Multiple vessel disease (≥ 2 vessels)")
    if thal == 3:
        flags.append("⚠️ Reversible perfusion defect on thal scan")

    if flags:
        st.markdown('<div class="section-label" style="margin-top:16px;">Clinical Flags</div>', unsafe_allow_html=True)
        for f in flags:
            st.warning(f)

    st.markdown("""
    <div class="disclaimer">
        ⚕️ <b>Research use only.</b> This tool is not a substitute for clinical judgment, 
        formal cardiac evaluation, or ACC/AHA guideline-based risk assessment. 
        Always correlate with patient history and physician expertise.
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown('<div class="section-label">Risk Assessment</div>', unsafe_allow_html=True)

    if predict_btn:
        payload = {
            "age": age, "sex": sex, "cp": cp,
            "trestbps": float(trestbps), "chol": float(chol),
            "fbs": fbs, "restecg": restecg,
            "thalach": float(thalach), "exang": exang,
            "oldpeak": float(oldpeak), "slope": slope,
            "ca": float(ca), "thal": thal
        }

        try:
            with st.spinner("Calculating risk..."):
                response = requests.post("http://localhost:8501/predict", json=payload, timeout=10)

            if response.status_code == 200:
                result = response.json()
                prob = result["cad_probability"]
                high_risk = result["high_risk"]
                pct = round(prob * 100, 1)

                # Risk level label
                if prob < 0.20:
                    risk_label = "LOW RISK"
                    risk_color = "#27ae60"
                    result_class = "result-low"
                    emoji = "✅"
                elif prob < 0.50:
                    risk_label = "MODERATE RISK"
                    risk_color = "#f39c12"
                    result_class = "result-low"
                    emoji = "⚠️"
                else:
                    risk_label = "HIGH RISK"
                    risk_color = "#e74c3c"
                    result_class = "result-high"
                    emoji = "🔴"

                st.markdown(f"""
                <div class="{result_class}">
                    <div class="result-title">{emoji} {risk_label}</div>
                    <div class="prob-number" style="color:{risk_color};">{pct}%</div>
                    <div class="prob-label">CAD Probability</div>
                    <div class="risk-bar-bg">
                        <div style="height:100%; width:{pct}%; background:linear-gradient(90deg,{risk_color},{risk_color}99); border-radius:99px; transition:width 1s ease;"></div>
                    </div>
                    <div style="font-size:0.82rem; color:#a8b8d0; margin-top:10px;">
                        Model threshold: 0.12 · {'Above threshold → flag for workup' if high_risk else 'Below threshold → lower suspicion'}
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Quick metrics
                hr_predicted = 220 - age
                hr_reserve = hr_predicted - thalach
                st.markdown(f"""
                <div class="metric-row">
                    <div class="metric-box">
                        <div class="metric-val">{hr_predicted}</div>
                        <div class="metric-lbl">Max HR Predicted</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-val">{hr_reserve}</div>
                        <div class="metric-lbl">HR Reserve</div>
                    </div>
                    <div class="metric-box">
                        <div class="metric-val">{'Yes' if high_risk else 'No'}</div>
                        <div class="metric-lbl">Flag for Workup</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Recommendation
                st.markdown("#### Clinical Recommendation")
                if prob >= 0.5:
                    st.error("**Refer for urgent cardiology evaluation.** Consider stress testing, coronary CTA, or catheterisation per ACC/AHA guidelines.")
                elif prob >= 0.2:
                    st.warning("**Schedule non-urgent cardiology review.** Optimise risk factors (BP, cholesterol, glucose). Repeat assessment in 3–6 months.")
                else:
                    st.success("**Continue primary prevention.** Reassess annually or if symptoms change. Lifestyle counselling recommended.")

            else:
                st.error(f"API error: {response.status_code} — {response.text}")

        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API. Make sure `app.py` is running in the other terminal window on port 8501.")
        except Exception as e:
            st.error(f"Unexpected error: {e}")

    else:
        st.markdown("""
        <div class="card" style="text-align:center; padding: 48px 24px;">
            <div style="font-size: 3rem; margin-bottom: 16px;">🫀</div>
            <div style="font-family:'DM Serif Display',serif; font-size:1.3rem; color:#e8edf5; margin-bottom:10px;">
                Ready to Assess
            </div>
            <p style="color:#7a90aa; font-size:0.9rem;">
                Adjust patient parameters in the left panel,<br>then click <b style="color:#e74c3c;">Assess CAD Risk</b>.
            </p>
        </div>
        """, unsafe_allow_html=True)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<p style="text-align:center; font-size:0.78rem; color:#4a5a6a;">
    Cleveland Heart Disease Dataset · Detrano et al. 1989 · 
    Model trained per TRIPOD-AI standards · 
    Not for clinical decision-making · Research prototype only
</p>
""", unsafe_allow_html=True)
