import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report


def train(csv_path, output_path):
    df = pd.read_csv(csv_path)

    expected_cols = ["temperature", "humidity", "wind_speed", "rainfall", "fire_risk"]
    missing = [c for c in expected_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    x = df[["temperature", "humidity", "wind_speed", "rainfall"]]
    y = df["fire_risk"]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=300, random_state=42)
    model.fit(x_train, y_train)

    preds = model.predict(x_test)
    print(classification_report(y_test, preds))

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model, output_path)
    print(f"Saved risk model to {output_path}")


if __name__ == "__main__":
    train("../dataset/weather_fire_data.csv", "../model/risk_model.pkl")
