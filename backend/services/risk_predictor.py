import os

import joblib
import numpy as np


class RiskPredictor:
    def __init__(self, model_path="model/risk_model.pkl"):
        self.model = None
        self.model_path = model_path

        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)

    def predict(self, temperature, humidity, wind_speed, rainfall):
        features = np.array([[temperature, humidity, wind_speed, rainfall]], dtype="float32")

        if self.model is None:
            score = 0.0
            score += (temperature - 20) * 0.05
            score += (40 - humidity) * 0.04
            score += wind_speed * 0.03
            score -= rainfall * 0.08
            probability = float(1 / (1 + np.exp(-score)))
        else:
            if hasattr(self.model, "predict_proba"):
                probability = float(self.model.predict_proba(features)[0][1])
            else:
                raw = float(self.model.predict(features)[0])
                probability = max(0.0, min(1.0, raw))

        if probability >= 0.7:
            level = "HIGH"
        elif probability >= 0.4:
            level = "MEDIUM"
        else:
            level = "LOW"

        return {"risk_probability": probability, "risk_level": level}
