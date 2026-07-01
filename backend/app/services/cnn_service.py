import logging
import io
import numpy as np
import tensorflow as tf
from PIL import Image

logger = logging.getLogger("raso_ai.cnn")

# Maximum image file size: 10MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024
CONFIDENCE_THRESHOLD = 0.7

class CNNService:
    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.class_names = [
            'ayam_goreng', 'ayam_pop', 'daging_rendang', 'dendeng_batokok',
            'gulai_ikan', 'gulai_tambusu', 'gulai_tunjang', 'telur_balado', 'telur_dadar'
        ]

    def load_model(self):
        """Load the CNN model from disk."""
        try:
            self.model = tf.keras.models.load_model(self.model_path)
            logger.info(f"✅ Model CNN berhasil dimuat dari: {self.model_path}")
            logger.info(f"   Classes: {self.class_names}")
        except FileNotFoundError:
            logger.error(f"❌ File model tidak ditemukan: {self.model_path}")
        except Exception as e:
            logger.error(f"❌ Gagal memuat model CNN: {e}")

    def predict(self, image_bytes: bytes) -> tuple[str, float]:
        """
        Predict the food class from image bytes.
        Returns (class_name, confidence) tuple.
        """
        if self.model is None:
            logger.warning("Model CNN belum dimuat, mengembalikan 'Unknown'")
            return "Unknown", 0.0

        # Validate input size
        if len(image_bytes) > MAX_IMAGE_SIZE:
            logger.warning(f"Gambar terlalu besar: {len(image_bytes)} bytes (max: {MAX_IMAGE_SIZE})")
            return "Error", 0.0

        if len(image_bytes) == 0:
            logger.warning("Gambar kosong (0 bytes)")
            return "Error", 0.0

        try:
            # Buka gambar dan ubah ukurannya
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            image = image.resize((224, 224))

            # Konversi ke array
            img_array = tf.keras.preprocessing.image.img_to_array(image)

            # Rescaling (sama dengan training)
            img_array = img_array / 255.0

            # Tambahkan dimensi batch
            img_array = tf.expand_dims(img_array, 0)

            # Prediksi
            predictions = self.model.predict(img_array, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])

            if confidence < CONFIDENCE_THRESHOLD:
                logger.info(f"⚠️ Confidence terlalu rendah ({confidence:.2%}), gambar kemungkinan bukan makanan Padang.")
                return "bukan_makanan", confidence

            predicted_class = self.class_names[predicted_class_idx]
            logger.info(f"🔍 Prediksi: {predicted_class} (confidence: {confidence:.2%})")

            return predicted_class, confidence

        except Exception as e:
            logger.error(f"Error during prediction: {e}")
            return "Error", 0.0

import os

# Konstruksi path absolut untuk data
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_PATH = os.path.join(BASE_DIR, "data", "model_makanan.h5")

# Singleton instance
cnn_service = CNNService(MODEL_PATH)
