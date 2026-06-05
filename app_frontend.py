import streamlit as st
import requests

# Page Styling Config
st.set_page_config(
    layout="wide", 
    page_title="NoFraud Sentinel Dashboard", 
    page_icon="🛡️"
)

st.title("🛡️ NoFraud Sentinel — Real-Time Detection Hub")
st.markdown("---")

# Layout breakdown: Balanced Columns for Inputs and Engine Output
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("🎛️ Live Transaction Simulator")
    st.write("Alter telemetry vectors below to observe adaptive friction system reactions.")
    
    # Core Account Inputs
    user_id = st.text_input("User ID Reference String", "USR_44912")
    channel = st.selectbox(
        "Payment Channel Rail", 
        ["UPI", "AEPS", "Credit Card", "Internet Banking"]
    )
    amount = st.number_input("Transaction Value (INR)", min_value=1.0, value=500.0)
    
    st.markdown("#### 📱 Device Telemetry & Biometrics")
    
    # Abstract numeric scale features mimicking the Kaggle dataset parameters 
    ip_score = st.slider(
        "Device/IP Location Mismatch Metric", 
        min_value=-2.0, max_value=2.0, value=0.0, step=0.1,
        help="Higher ratings simulate a severe mismatch in user's typical location profiles."
    )
    
    behavior_score = st.slider(
        "Behavioral Rhythm Anomaly Index", 
        min_value=-2.0, max_value=2.0, value=0.0, step=0.1,
        help="Higher values replicate unusual typing speed bursts or automated script/bot cadences."
    )
    
    # Conditional block: Biometric scanning slider appears only if the channel is AEPS
    liveness = 1.0
    if channel == "AEPS":
        liveness = st.slider(
            "Aadhaar Biometric Fingerprint Liveness Metric", 
            min_value=0.0, max_value=1.0, value=1.0, step=0.05,
            help="Dropping below 0.5 triggers an instant block against synthetic silicone fingerprint molds."
        )

    # Fire Request Trigger Button
    if st.button("🚀 Process Secure Payment Rail"):
        payload = {
            "user_id": user_id,
            "amount": amount,
            "payment_channel": channel,
            "ip_mismatch_score": ip_score,
            "behavioral_anomaly_index": behavior_score,
            "aepps_liveness_score": liveness
        }
        
        try:
            # Post request to local FastAPI instance
            response = requests.post("http://127.0.0.1:8000/api/v1/verify", json=payload).json()
            st.session_state['latest_res'] = response
        except requests.exceptions.ConnectionError:
            st.error("❌ Transmission Failure: The NoFraud Core Backend Core engine appears offline. Please ensure 'app_backend.py' is running via Uvicorn.")

with col2:
    st.subheader("📊 Engine Evaluation Matrix")
    
    # If a response has been stored in state, process and visualize the output UI components
    if 'latest_res' in st.session_state:
        res = st.session_state['latest_res']
        status = res.get("status")
        score = res.get("risk_score", 0)
        reason = res.get("reason", "No analytical logs captured.")
        
        # 1. Traffic Light Routing Dynamic UI Boxes
        if status == "GREEN":
            st.success(f"### 🟢 TRANSACTION APPROVED\n\n**Risk Rating:** `{score}/1000`  \n**Status:** Secure Channel Verification complete.  \n\n*Action Log:* {reason}")
        elif status == "YELLOW":
            st.warning(f"### 🟡 STEP-UP MFA REQUIRED\n\n**Risk Rating:** `{score}/1000`  \n**Status:** Intercepting suspicious telemetry mismatch.  \n\n*Action Log:* {reason}")
        elif status == "RED":
            st.error(f"### 🔴 THREAT LOCKED DOWN\n\n**Risk Rating:** `{score}/1000`  \n**Status:** Core Account Block Triggered.  \n\n*Action Log:* {reason}")
            
        # 2. Risk Meter Bar Graph Rendering
        st.markdown("**Core Probability Risk Index Meter**")
        st.progress(min(max(score / 1000.0, 0.0), 1.0))
        
    else:
        st.info("💡 Awaiting transaction stream inputs. Click 'Process Secure Payment Rail' on the left panel to execute an ingestion string.")
        
    st.markdown("---")
    
    # 3. Last-Mile Delivery Closing Verification Module (Prevents Friendly Fraud disputes)
    st.subheader("📦 Friendly Fraud Ledger Control")
    order_id = st.text_input("Active Shipping Identifier Link", "ORD_2026_99X")
    
    if st.button("Verify Proof of Delivery (POD) Tracking"):
        try:
            pod_res = requests.post(f"http://127.0.0.1:8000/api/v1/pod/update?order_id={order_id}&verified=true").json()
            st.info(f"✅ Immutable Audit Trail Ledger Logged: Order ID `{pod_res.get('order_id')}` updated to status `{pod_res.get('proof_of_delivery')}`.")
        except requests.exceptions.ConnectionError:
            st.error("❌ Database Write Failure: Could not sync telemetry ledger with the core backend engine.")