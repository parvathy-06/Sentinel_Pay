import os
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="NoFraud Sentinel Engine")

# Global variables for AI Engine
model = None
scaler = None

# Safety check to prevent crashing/silent shutdown on startup
try:
    if os.path.exists("nofraud_model.pkl") and os.path.exists("scaler.pkl"):
        model = joblib.load("nofraud_model.pkl")
        scaler = joblib.load("scaler.pkl")
        print("✅ AI Engine Loaded: nofraud_model.pkl and scaler.pkl are online.")
    else:
        print("⚠️ WARNING: Model files not found! Please run 'train_model.py' first.")
except Exception as e:
    print(f"❌ ERROR loading model files: {e}")

# In-Memory Databases for Hackathon Demo (Velocity & POD Tracking)
MOCK_VELOCITY_DB = {}
MOCK_POD_DB = {}

class TransactionPayload(BaseModel):
    user_id: str
    amount: float
    payment_channel: str             # UPI, AEPS, Credit Card, Internet Banking
    ip_mismatch_score: float         # Slider value between -2.0 and 2.0
    behavioral_anomaly_index: float  # Slider value between -2.0 and 2.0
    aepps_liveness_score: float      # Slider value between 0.0 and 1.0


@app.get("/")
def read_root():
    return {
        "status": "Online",
        "engine": "NoFraud Sentinel Core",
        "model_loaded": model is not None
    }


@app.post("/api/v1/verify")
async def verify_transaction(payload: TransactionPayload):
    # 1. Hard Rule: AEPS Liveness Check (Fingerprint Spoofing Guard)
    if payload.payment_channel == "AEPS" and payload.aepps_liveness_score < 0.5:
        return {
            "status": "RED", 
            "risk_score": 999, 
            "reason": "AEPS Biometric Spoof Detected! Failed liveness signature check."
        }

    # 2. Hard Rule: Velocity Check (Quick burst transaction attack)
    user = payload.user_id
    if user in MOCK_VELOCITY_DB and MOCK_VELOCITY_DB[user] >= 3:
         return {
             "status": "RED", 
             "risk_score": 850, 
             "reason": "Velocity Limit Tripped! Too many rapid transactions on this account."
         }
    
    # 3. Fallback check if AI model isn't built yet
    if model is None or scaler is None:
        # Fallback basic logic for testing if user skipped train_model.py
        if payload.amount > 20000 or payload.ip_mismatch_score > 1.5:
            return {"status": "YELLOW", "risk_score": 500, "reason": "Rule Fallback: High amount or location shift. MFA Required."}
        return {"status": "GREEN", "risk_score": 100, "reason": "Rule Fallback: Parameters look normal."}

    # 4. AI Predictive Scoring Engine
    try:
        # Reconstruct structural input array matching what the scaler expects (29 features)
        base_features = np.zeros(29)
        base_features[0] = payload.amount
        base_features[1] = payload.ip_mismatch_score
        base_features[2] = payload.behavioral_anomaly_index
        
        scaled_features = scaler.transform([base_features])
        fraud_probability = model.predict_proba(scaled_features)[0][1]
        risk_score = int(fraud_probability * 1000)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI scoring pipeline failed: {str(e)}")

    # 5. Adaptive Friction Logic (Traffic Light Core Routing)
    if risk_score < 250:
        # Log successful transaction toward velocity limit counter
        MOCK_VELOCITY_DB[user] = MOCK_VELOCITY_DB.get(user, 0) + 1
        return {
            "status": "GREEN", 
            "risk_score": risk_score, 
            "reason": "Normal transaction parameters verified. Processing seamlessly."
        }
    elif 250 <= risk_score < 650:
        return {
            "status": "YELLOW", 
            "risk_score": risk_score, 
            "reason": "Unusual device telemetry or behavioral mismatch detected. Step-up MFA Required."
        }
    else:
        return {
            "status": "RED", 
            "risk_score": risk_score, 
            "reason": "High-risk predictive anomaly detected by NoFraud AI."
        }


@app.post("/api/v1/pod/update")
async def update_pod(order_id: str, verified: bool):
    MOCK_POD_DB[order_id] = "VERIFIED" if verified else "DISPUTED"
    return {"order_id": order_id, "proof_of_delivery": MOCK_POD_DB[order_id]}