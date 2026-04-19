import os

import numpy as np
from utils.preprocessing import preprocess_image


class ImagePredictor:
    def __init__(self, model_path="model/fire_model.h5"):
        self.model = None
        self.model_path = model_path

        if os.path.exists(self.model_path):
            try:
                import tensorflow as tf

                self.model = tf.keras.models.load_model(self.model_path)
            except Exception:
                self.model = None

    def predict(self, file_storage):
        image = preprocess_image(file_storage)

        if self.model is None:
            red_channel = np.mean(image[0, :, :, 0])
            green_channel = np.mean(image[0, :, :, 1])
            fire_score = float(max(0.0, min(1.0, (red_channel - green_channel) + 0.5)))
        else:
            raw = self.model.predict(image, verbose=0)
            fire_score = float(raw[0][0])

        label = "Fire" if fire_score >= 0.5 else "No Fire"
        confidence = fire_score if label == "Fire" else (1.0 - fire_score)

        return {
            "label": label,
            "confidence": round(confidence, 4),
            "fire_probability": round(fire_score, 4),
        }
