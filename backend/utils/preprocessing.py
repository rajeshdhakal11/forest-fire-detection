from PIL import Image
import numpy as np


def preprocess_image(file_storage, target_size=(224, 224)):
    image = Image.open(file_storage.stream).convert("RGB")
    image = image.resize(target_size)
    arr = np.array(image, dtype="float32") / 255.0
    return np.expand_dims(arr, axis=0)
