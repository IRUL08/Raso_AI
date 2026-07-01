import logging
# pyrefly: ignore [missing-import]
from transformers import AutoModelForCausalLM, AutoTokenizer
import os

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger("download_model")

MODEL_NAME = "Qwen/Qwen1.5-0.5B-Chat" # Model sangat ringan (~1 GB RAM)

def download():
    logger.info(f"Mendownload/Memverifikasi model {MODEL_NAME}...")
    logger.info("Ini hanya perlu dilakukan sekali.")
    
    try:
        # Ini akan otomatis mendownload model ke cache HuggingFace jika belum ada
        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
        logger.info("✅ Model berhasil diunduh dan siap digunakan!")
    except Exception as e:
        logger.error(f"❌ Gagal mendownload model: {e}")

if __name__ == "__main__":
    download()
