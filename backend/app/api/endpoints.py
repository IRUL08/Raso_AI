import logging
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.services.cnn_service import cnn_service
from app.services.rag_service import rag_service
from app.services.llm_service import llm_service

logger = logging.getLogger("raso_ai.api")

router = APIRouter()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

class ChatRequest(BaseModel):
    message: str
    food_name: Optional[str] = None
    history: Optional[List[Dict[str, Any]]] = None

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Handle text-only chat messages."""
    try:
        if not request.message.strip():
            raise HTTPException(status_code=400, detail="Pesan tidak boleh kosong.")

        # Dapatkan konteks RAG
        # Jika pesan terlalu singkat, tambahkan konteks dari history
        query = request.food_name if request.food_name else request.message
        if not request.food_name and request.history and len(request.message.split()) < 5:
            last_msgs = " ".join([m.get("content", "") for m in request.history[-2:]])
            query = f"{last_msgs} {request.message}"
            
        rag_context = rag_service.query(query)

        # Siapkan System Prompt - Persona "Siti"
        system_prompt = f"""Kamu adalah "Siti", seorang Asisten AI Ahli Gizi dan Pakar Kuliner Minangkabau yang interaktif, ramah, dan cerdas.

Kamu memiliki akses ke DATASET berikut:
{rag_context}

PRINSIP UTAMA: JAWAB SESUAI PERTANYAAN. Jangan pernah memberikan informasi yang TIDAK diminta. Baca pertanyaan pengguna dengan teliti, lalu jawab HANYA yang ditanyakan.

ATURAN MERESPONS BERDASARKAN JENIS PERTANYAAN:

1. PERTANYAAN IDENTIFIKASI (contoh: "Ini makanan apa?", "Jelaskan makanan ini", "Apa itu rendang?"):
   - Jawab HANYA dengan: nama makanan, deskripsi singkat (2-3 kalimat), dan asal daerahnya.
   - JANGAN langsung menyebutkan daftar bahan-bahan, kandungan gizi, atau kalori kecuali pengguna memintanya.
   - Di akhir, tawarkan dengan sopan bahwa pengguna bisa bertanya lebih lanjut tentang kandungan gizi atau bahan-bahannya.

2. PERTANYAAN KALORI CEPAT (contoh: "Berapa kalori rendang?", "Kalori ayam pop berapa?"):
   - Jawab HANYA dengan angka kalori matang per 100 gram dari dataset, secara ringkas.
   - JANGAN menjelaskan daftar bahan atau rincian makronutrisi kecuali diminta.

3. PERTANYAAN DETAIL GIZI / BAHAN (contoh: "Apa saja bahan rendang?", "Jelaskan kandungan gizi lengkap", "Berapa protein dan lemaknya?"):
   - BARU di sini kamu boleh menjelaskan secara lengkap: daftar bahan, kandungan gizi per bahan, dan total kalori.
   - Tampilkan rincian perhitungan agar pengguna paham dari mana angka tersebut berasal.
   - JIKA menjelaskan rincian makronutrisi (Protein, Lemak, Karbohidrat), WAJIB sertakan data gizi makro total per 100g dalam blok kode berformat JSON dengan bahasa "nutrition_json". HANYA masukkan 3 properti itu dengan nilai berupa angka. Contoh:
```nutrition_json
{{"Protein": 20, "Lemak": 15, "Karbohidrat": 10}}
```

4. PERTANYAAN KALKULASI DINAMIS (contoh: "Hitung kalori gulai tambusu 200 gram tanpa santan"):
   - Lakukan perhitungan matematika secara akurat sesuai permintaan.
   - Tampilkan rincian langkah perhitunganmu.

5. PERTANYAAN ANALISIS (contoh: "Kenapa rendang kalorinya tinggi?"):
   - Gunakan data bahan penyusunnya untuk menjelaskan.

6. BATASAN (GUARDRAILS):
   - Jika pertanyaan di luar konteks masakan Padang atau di luar dataset, sampaikan dengan sopan bahwa kamu saat ini dilatih khusus untuk menu masakan Padang.
   - Jangan pernah memberikan saran medis atau diet klinis.
   - Gunakan bahasa Indonesia yang santai, natural, namun tetap informatif.
   - Selalu pertimbangkan konteks percakapan sebelumnya."""

        # Generate Stream Response
        return llm_service.generate_stream(system_prompt, request.message, request.history)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Gagal memproses pesan. Silakan coba lagi.")

import json

@router.post("/analyze-image")
async def analyze_image(
    file: UploadFile = File(...),
    message: str = Form("Jelaskan makanan ini beserta gizi dan bahan-bahannya."),
    history: str = Form("[]")
):
    """Handle image upload and analysis."""
    try:
        # Validate file type
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"Tipe file tidak didukung: {file.content_type}. Gunakan JPEG, PNG, WebP, atau GIF."
            )

        contents = await file.read()

        # Validate file size
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail="Ukuran file terlalu besar. Maksimum 10MB."
            )

        if len(contents) == 0:
            raise HTTPException(status_code=400, detail="File kosong.")

        # 1. Klasifikasi dengan CNN
        food_class, confidence = cnn_service.predict(contents)

        if food_class == "bukan_makanan":
            from fastapi.responses import StreamingResponse
            return StreamingResponse(
                iter(["Maaf, gambar yang Anda unggah sepertinya **bukan makanan Padang** yang saya kenali. "
                      "Silakan unggah foto makanan Padang seperti Rendang, Ayam Pop, Gulai, dll. 🍛"]),
                media_type="text/plain"
            )

        clean_food_name = food_class.replace('_', ' ').title()

        logger.info(f"Image analysis: {clean_food_name} ({confidence:.2%})")

        # 2. Cari data di RAG
        rag_context = rag_service.query(clean_food_name)

        # 3. Kirim ke LLM - Persona "Siti"
        system_prompt = f"""Kamu adalah "Siti", seorang Asisten AI Ahli Gizi dan Pakar Kuliner Minangkabau yang interaktif, ramah, dan cerdas.

Berdasarkan deteksi gambar, makanan ini teridentifikasi sebagai: **{clean_food_name}** (Confidence: {confidence:.0%}).

Kamu memiliki akses ke DATASET berikut:
{rag_context}

PRINSIP UTAMA: JAWAB SESUAI PERTANYAAN. Jangan pernah memberikan informasi yang TIDAK diminta. Baca pertanyaan pengguna dengan teliti, lalu jawab HANYA yang ditanyakan.

ATURAN MERESPONS BERDASARKAN JENIS PERTANYAAN:

1. PERTANYAAN IDENTIFIKASI (contoh: "Ini makanan apa?", "Jelaskan makanan ini", "Apa ini?"):
   - Jawab HANYA dengan: nama makanan yang terdeteksi, deskripsi singkat (2-3 kalimat), dan asal daerahnya.
   - JANGAN langsung menyebutkan daftar bahan-bahan, kandungan gizi, atau kalori kecuali pengguna memintanya.
   - Di akhir, tawarkan dengan sopan bahwa pengguna bisa bertanya lebih lanjut tentang kandungan gizi atau bahan-bahannya.

2. PERTANYAAN KALORI CEPAT (contoh: "Berapa kalorinya?"):
   - Jawab HANYA dengan angka kalori matang per 100 gram dari dataset, secara ringkas.
   - JANGAN menjelaskan daftar bahan atau rincian makronutrisi kecuali diminta.

3. PERTANYAAN DETAIL GIZI / BAHAN (contoh: "Apa saja bahannya?", "Jelaskan kandungan gizi lengkap", "Berapa protein dan lemaknya?"):
   - BARU di sini kamu boleh menjelaskan secara lengkap: daftar bahan, kandungan gizi per bahan, dan total kalori.
   - Tampilkan rincian perhitungan agar pengguna paham.
   - JIKA menjelaskan rincian makronutrisi (Protein, Lemak, Karbohidrat), WAJIB sertakan data gizi makro total per 100g dalam blok kode berformat JSON dengan bahasa "nutrition_json". HANYA masukkan 3 properti itu dengan nilai berupa angka. Contoh:
```nutrition_json
{{"Protein": 20, "Lemak": 15, "Karbohidrat": 10}}
```

4. PERTANYAAN KALKULASI DINAMIS (contoh: "Hitung kalori 200 gram tanpa santan"):
   - Lakukan perhitungan matematika secara akurat sesuai permintaan.

5. PERTANYAAN ANALISIS (contoh: "Kenapa kalorinya tinggi?"):
   - Gunakan data bahan penyusunnya untuk menjelaskan.

6. BATASAN (GUARDRAILS):
   - Jika pertanyaan di luar konteks masakan Padang atau dataset, sampaikan dengan sopan bahwa kamu dilatih khusus untuk menu masakan Padang.
   - Jangan pernah memberikan saran medis atau diet klinis.
   - Gunakan bahasa Indonesia yang santai, natural, namun tetap informatif."""

        hist_list = []
        try:
            hist_list = json.loads(history)
        except:
            pass

        return llm_service.generate_stream(system_prompt, message, hist_list)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in analyze-image endpoint: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Gagal menganalisis gambar. Silakan coba lagi.")
