import logging
import os
import time
from fastapi.responses import StreamingResponse
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("raso_ai.llm")

class LLMService:
    def __init__(self):
        self.api_key = os.environ.get("GROQ_API_KEY")
        self.model_name = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.client = None
        
        if self.api_key:
            try:
                self.client = Groq(api_key=self.api_key)
                logger.info(f"✅ Client Groq berhasil diinisialisasi dengan model {self.model_name}!")
            except Exception as e:
                logger.error(f"⚠️ Gagal inisialisasi Groq client: {e}")
        else:
            logger.error("⚠️ GROQ_API_KEY tidak ditemukan di .env")

    def generate_stream(self, system_prompt: str, user_prompt: str, history: list = None):
        """Generate a streaming response using Groq API."""
        
        if self.client is None:
            logger.warning("Groq client belum siap.")
            def mock_stream():
                mock_text = (
                    "⚠️ **Sistem LLM belum terhubung ke Groq.**\n\n"
                    "Mohon pastikan API Key sudah dimasukkan dengan benar di file `.env`.\n\n"
                    "---\n\n"
                    f"**Pesan Anda:** {user_prompt}\n\n"
                )
                for word in mock_text.split():
                    yield word + " "
                    time.sleep(0.03)
            return StreamingResponse(mock_stream(), media_type="text/plain")

        messages = [{"role": "system", "content": system_prompt}]
        if history:
            for msg in history:
                if isinstance(msg, dict) and "role" in msg and "content" in msg:
                    role = msg["role"] if msg["role"] in ["user", "assistant"] else "user"
                    messages.append({"role": role, "content": str(msg["content"])})
        messages.append({"role": "user", "content": user_prompt})

        try:
            stream = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.7,
                max_completion_tokens=512,
                top_p=0.9,
                stream=True,
            )

            def llm_stream():
                for chunk in stream:
                    if chunk.choices[0].delta.content is not None:
                        yield chunk.choices[0].delta.content

            return StreamingResponse(llm_stream(), media_type="text/plain")
            
        except Exception as e:
            logger.error(f"Error during Groq LLM streaming: {e}")
            def error_stream():
                yield f"\n\n⚠️ Terjadi kesalahan saat memproses jawaban dari Groq: {str(e)}"
            return StreamingResponse(error_stream(), media_type="text/plain")

llm_service = LLMService()
