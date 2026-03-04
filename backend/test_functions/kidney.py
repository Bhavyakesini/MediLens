import tensorflow as tf
import numpy as np
import cv2

model = tf.keras.models.load_model('kidney_model.h5')
labels = ['Cyst', 'Normal', 'Stone', 'Tumor']  # Adjust if needed

def predict_kidney(image_path):
    try:
        img = cv2.imread(image_path)
        img = cv2.resize(img, (224, 224))  # ✅ Match your model's input shape
        img = img / 255.0
        img = np.expand_dims(img, axis=0)

        pred = model.predict(img)
        pred_class = labels[np.argmax(pred)]
        return pred_class
    except Exception as e:
        print("🔥 Error in predict_kidney:", str(e))
        return "Prediction Failed"
