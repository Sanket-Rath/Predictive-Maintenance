from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import confusion_matrix, classification_report

# Load multiclass XGBoost model + encoders
_BASE_DIR = Path(__file__).resolve().parent
pkg_failure = joblib.load(_BASE_DIR / "models" / "failure_type_model.pkl")

ct_failure = pkg_failure["column_transformer"]
le_failure = pkg_failure["label_encoder_failure"]
xgb_failure_type_model = pkg_failure["model"]


# ------------------------------------------------------
#   Decode numeric prediction → readable label
# ------------------------------------------------------
def decode_failure_type(encoded_value: int):
    return le_failure.inverse_transform([encoded_value])[0]


# ------------------------------------------------------
#   EVALUATE MODEL (Used for MCC, CM, CR)
# ------------------------------------------------------
def evaluate_failure_type(df: pd.DataFrame):
    """
    df must contain:
      Type, Air temperature [K], Process temperature [K],
      Rotational speed [rpm], Torque [Nm], Tool wear [min], Failure Type
    """

    y_true = df["Failure Type"]
    X = df.drop(columns=["Failure Type"])

    X_trans = ct_failure.transform(X)

    y_pred = xgb_failure_type_model.predict(X_trans)
    y_pred_labels = le_failure.inverse_transform(y_pred)
    y_true_labels = y_true.values

    print("\nCONFUSION MATRIX:")
    print(confusion_matrix(y_true_labels, y_pred_labels))

    print("\nCLASSIFICATION REPORT:")
    print(classification_report(y_true_labels, y_pred_labels))

    return {
        "confusion_matrix": confusion_matrix(y_true_labels, y_pred_labels),
        "classification_report": classification_report(y_true_labels, y_pred_labels, output_dict=True),
    }
