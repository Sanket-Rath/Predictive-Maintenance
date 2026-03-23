from pathlib import Path

import joblib
import pandas as pd

# ---------------------------------------
# LOAD BOTH XGBOOST MODELS + PREPROCESSING
# ---------------------------------------

# Resolve paths reliably on Vercel (serverless cwd may vary)
_BASE_DIR = Path(__file__).resolve().parent

# Binary failure model (Target 0/1)
pkg_target = joblib.load(_BASE_DIR / "models" / "target_model.pkl")
ct_target = pkg_target["column_transformer"]
xgb_target_model = pkg_target["model"]

# Multiclass failure type model
pkg_failure = joblib.load(_BASE_DIR / "models" / "failure_type_model.pkl")
ct_failure = pkg_failure["column_transformer"]
le_failure = pkg_failure["label_encoder_failure"]
xgb_failure_type_model = pkg_failure["model"]


# ------------------------------------------------------
#    1️⃣ FUNCTION — Predict Binary Failure (0 or 1)
# ------------------------------------------------------
def predict_target_failure(df: pd.DataFrame):
    """
    Input: df with columns:
        Type, Air temperature [K], Process temperature [K],
        Rotational speed [rpm], Torque [Nm], Tool wear [min]
    Output: 0 (no failure) or 1 (failure)
    """
    # Ensure correct column order and data types
    expected_columns = ["Type", "Air temperature [K]", "Process temperature [K]", 
                       "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]"]
    
    # Reorder columns if needed
    df = df[expected_columns]
    
    # Ensure Type is string type
    df["Type"] = df["Type"].astype(str)
    
    X_trans = ct_target.transform(df)
    pred = xgb_target_model.predict(X_trans)[0]
    return int(pred)


def predict_target_failure_proba(df: pd.DataFrame):
    """
    Output: probability of failure class (1.0 means high failure risk)
    """
    expected_columns = ["Type", "Air temperature [K]", "Process temperature [K]",
                        "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]"]

    df = df[expected_columns].copy()
    df["Type"] = df["Type"].astype(str)

    X_trans = ct_target.transform(df)
    if hasattr(xgb_target_model, "predict_proba"):
        return float(xgb_target_model.predict_proba(X_trans)[0][1])

    pred = xgb_target_model.predict(X_trans)[0]
    return 1.0 if int(pred) == 1 else 0.0


# ------------------------------------------------------
#    2️⃣ FUNCTION — Predict Failure Type (multiclass)
# ------------------------------------------------------
def predict_failure_type_model(df: pd.DataFrame):
    """
    Output: encoded class (0,1,2,3,4)
    Note: The model expects Type as numeric: L=0, M=1, H=2
    """
    # Ensure correct column order and data types
    expected_columns = ["Type", "Air temperature [K]", "Process temperature [K]", 
                       "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]"]
    
    # Reorder columns if needed
    df = df[expected_columns].copy()
    
    # Convert Type from string ('L', 'M', 'H') to numeric (0, 1, 2)
    # The StandardScaler expects numeric input
    type_mapping = {'L': 0, 'M': 1, 'H': 2}
    df["Type"] = df["Type"].map(type_mapping).astype(float)
    
    # Ensure all numeric columns are float
    numeric_cols = ["Air temperature [K]", "Process temperature [K]", 
                    "Rotational speed [rpm]", "Torque [Nm]", "Tool wear [min]"]
    for col in numeric_cols:
        df[col] = df[col].astype(float)
    
    X_trans = ct_failure.transform(df)
    pred = xgb_failure_type_model.predict(X_trans)[0]
    return int(pred)
