import joblib
import pandas as pd
import warnings
warnings.filterwarnings("ignore")

# Load trained IDS model once at import time
import os as _os
_model_path = _os.path.abspath(_os.path.join(_os.path.dirname(__file__), '..', 'model', 'ids_pipeline.pkl'))
model = joblib.load(_model_path)


def predict(features_df: pd.DataFrame):
    """
    Accept a DataFrame with the correct feature columns (as returned by
    extract_features) and return (prediction, attack_confidence).

    prediction: 1 = attack, 0 = normal
    attack_confidence: probability of attack class (0-1)
    """
    prediction = model.predict(features_df)[0]
    probability = model.predict_proba(features_df)[0]
    # probability[1] is the probability of class 1 (attack)
    attack_confidence = float(probability[1])
    return int(prediction), attack_confidence
