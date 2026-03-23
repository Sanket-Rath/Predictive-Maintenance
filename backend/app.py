import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import pandas as pd
import requests

# Import functions in a way that works for both:
# 1) local run: `python app.py` from backend/
# 2) package import on Vercel: `from backend.app import app`
try:
    from backend.classification import (
        predict_target_failure,
        predict_target_failure_proba,
        predict_failure_type_model
    )
    from backend.mcc import decode_failure_type
except ModuleNotFoundError:
    from classification import (
        predict_target_failure,
        predict_target_failure_proba,
        predict_failure_type_model
    )
    from mcc import decode_failure_type

# -------------------------
#   GROQ AI CONFIG
# -------------------------
def _read_key_from_env_example() -> str:
    env_example_path = Path(__file__).resolve().parent / ".env.example"
    if not env_example_path.exists():
        return ""

    for raw_line in env_example_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() == "GROQ_API_KEY":
            return value.strip().strip('"').strip("'")
    return ""


GROQ_API_KEY = os.getenv("GROQ_API_KEY") or _read_key_from_env_example()
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
FAILURE_THRESHOLD = float(os.getenv("FAILURE_THRESHOLD", "0.35"))


def _is_hazardous_input(data: "MachineInput") -> bool:
    # Practical safety guards for very risky operating conditions.
    if data.tool_wear >= 250:
        return True
    if data.torque >= 75 and data.rotational_speed <= 1200:
        return True
    if (data.process_temp - data.air_temp) >= 25:
        return True
    return False


def groq_ai_response(prediction, failure_type, inputs):
    if not GROQ_API_KEY:
        return _generate_fallback_analysis(prediction, failure_type, inputs, "missing_api_key")

    prompt = f"""You are a Predictive Maintenance AI Expert.

Machine Input:
- Machine Type: {inputs.Type}
- Air Temperature: {inputs.air_temp} K
- Process Temperature: {inputs.process_temp} K
- Rotational Speed: {inputs.rotational_speed} RPM
- Torque: {inputs.torque} Nm
- Tool Wear: {inputs.tool_wear} min

Failure Prediction: {prediction}
Failure Type: {failure_type}

Provide a short, expert explanation in 3-4 lines and a recommendation."""

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    # Try active model names first, then fall back.
    models_to_try = [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "gemma2-9b-it"
    ]

    body = {
        "model": models_to_try[0],  # Start with first model
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 200
    }

    try:
        res = requests.post(GROQ_API_URL, json=body, headers=headers, timeout=30)
        
        # If first model fails, try others
        if res.status_code != 200:
            for model in models_to_try[1:]:
                body["model"] = model
                res = requests.post(GROQ_API_URL, json=body, headers=headers, timeout=30)
                if res.status_code == 200:
                    break
        
        res.raise_for_status()
        response_data = res.json()
        
        if "choices" in response_data and len(response_data["choices"]) > 0:
            return response_data["choices"][0]["message"]["content"]
        else:
            return "AI analysis: Unable to generate response. Please check the prediction results above."
            
    except requests.exceptions.HTTPError:
        # HTTP errors (400, 401, etc.) - show user-friendly message
        return _generate_fallback_analysis(prediction, failure_type, inputs, "api_error")
    except requests.exceptions.RequestException:
        # Connection/network errors - show user-friendly message
        return _generate_fallback_analysis(prediction, failure_type, inputs, "network_error")
    except Exception:
        # Other errors - show user-friendly message
        return _generate_fallback_analysis(prediction, failure_type, inputs, "api_error")


def _generate_fallback_analysis(prediction, failure_type, inputs, error_type=""):
    """Generate a basic analysis when Groq API is unavailable"""
    analysis = f"Analysis for Machine Type {inputs.Type}:\n\n"
    
    if prediction == "Failure":
        analysis += f"⚠️ Failure Detected: {failure_type if failure_type != 'N/A' else 'General Failure'}\n\n"
        analysis += "Recommendations:\n"
        analysis += "- Schedule immediate maintenance inspection\n"
        analysis += "- Monitor temperature and torque levels closely\n"
        if inputs.tool_wear > 200:
            analysis += "- High tool wear detected - consider tool replacement\n"
        if abs(inputs.process_temp - inputs.air_temp) > 20:
            analysis += "- Significant temperature differential - check cooling system\n"
    else:
        analysis += "✅ No Failure Predicted\n\n"
        analysis += "Machine operating within normal parameters. Continue regular maintenance schedule.\n"
    
    # Show a simple, user-friendly note only if there was an error
    # Don't show technical error details to the user
    if error_type:
        analysis += "\n(Note: Enhanced AI analysis temporarily unavailable. Basic analysis provided above.)"
    
    return analysis


# -------------------------
# FASTAPI APP
# -------------------------
app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MachineInput(BaseModel):
    Type: str
    air_temp: float
    process_temp: float
    rotational_speed: float
    torque: float
    tool_wear: float


@app.get("/")
def home():
    return {"status": "API is running"}


# -------------------------------------------------------
#   1️⃣ Predict BINARy FAILURE (XGBoost → xgb_target_model)
# -------------------------------------------------------
@app.post("/predict_failure")
def predict_failure_api(data: MachineInput):
    try:
        # Convert input to DataFrame for model with explicit data types
        df = pd.DataFrame([{
            "Type": str(data.Type),  # Ensure Type is string
            "Air temperature [K]": float(data.air_temp),
            "Process temperature [K]": float(data.process_temp),
            "Rotational speed [rpm]": float(data.rotational_speed),
            "Torque [Nm]": float(data.torque),
            "Tool wear [min]": float(data.tool_wear)
        }])
        
        # Ensure Type column is object type (string)
        df["Type"] = df["Type"].astype(str)

        model_pred = predict_target_failure(df)  # returns 0 or 1
        failure_probability = predict_target_failure_proba(df)
        hazardous = _is_hazardous_input(data)

        final_failure = (
            model_pred == 1
            or failure_probability >= FAILURE_THRESHOLD
            or hazardous
        )
        result_text = "Failure" if final_failure else "No Failure"

        ai_msg = groq_ai_response(prediction=result_text, failure_type="N/A", inputs=data)

        return {
            "success": True,
            "failure_prediction": result_text,
            "failure_probability": round(float(failure_probability), 4),
            "decision_meta": {
                "model_pred": int(model_pred),
                "threshold": FAILURE_THRESHOLD,
                "hazardous_override": hazardous
            },
            "ai_message": ai_msg
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# -------------------------------------------------------
#   2️⃣ Predict FAILURE TYPE (XGBoost → xgb_failure_type_model)
# -------------------------------------------------------
@app.post("/predict_failure_type")
def predict_failure_type_api(data: MachineInput):
    try:
        # Create DataFrame with explicit data types
        df = pd.DataFrame([{
            "Type": str(data.Type),  # Ensure Type is string
            "Air temperature [K]": float(data.air_temp),
            "Process temperature [K]": float(data.process_temp),
            "Rotational speed [rpm]": float(data.rotational_speed),
            "Torque [Nm]": float(data.torque),
            "Tool wear [min]": float(data.tool_wear)
        }])
        
        # Ensure Type column is object type (string)
        df["Type"] = df["Type"].astype(str)

        encoded_pred = predict_failure_type_model(df)       # numeric class
        failure_type_label = decode_failure_type(encoded_pred)  # convert to string

        prediction_label = "No Failure" if failure_type_label == "No Failure" else "Failure"
        ai_msg = groq_ai_response(
            prediction=prediction_label,
            failure_type=failure_type_label,
            inputs=data
        )

        return {
            "success": True,
            "failure_type_prediction": failure_type_label,
            "ai_message": ai_msg
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # Start server on port 5000
    # Alternative: uvicorn app:app --reload --port 5000 --host 0.0.0.0
    uvicorn.run("app:app", host="0.0.0.0", port=5000, reload=True)
