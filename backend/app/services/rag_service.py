import json
import os
import logging
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

logger = logging.getLogger("raso_ai.rag")

class RAGService:
    def __init__(self, makanan_path: str, gizi_path: str, resep_path: str):
        self.makanan_path = makanan_path
        self.gizi_path = gizi_path
        self.resep_path = resep_path
        self.vector_store = None
        self.raw_data = None
        self._initialize()

    def _initialize(self):
        """Initialize embeddings and knowledge base with error handling."""
        try:
            self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
            self._load_knowledge_base()
        except Exception as e:
            logger.error(f"Gagal menginisialisasi RAG service: {e}")
            logger.warning("RAG akan berjalan dalam mode fallback (tanpa vector search)")
            self.embeddings = None
            self._load_raw_data()

    def _load_raw_data(self):
        """Load raw JSON data as fallback when embeddings fail."""
        try:
            if os.path.exists(self.makanan_path):
                with open(self.makanan_path, 'r', encoding='utf-8') as f:
                    self.raw_data = {"makanan": json.load(f)}
                logger.info("Raw data loaded as fallback.")
            else:
                logger.error("Data file makanan.json not found for fallback.")
        except Exception as e:
            logger.error(f"Gagal memuat raw data: {e}")

    def _load_knowledge_base(self):
        """Load and index the knowledge base into FAISS from 3 files."""
        logger.info("Memuat Knowledge Base dari JSON terpisah...")
        documents = []

        if not (os.path.exists(self.makanan_path) and os.path.exists(self.gizi_path) and os.path.exists(self.resep_path)):
            logger.error("Satu atau lebih file JSON data tidak ditemukan!")
            return

        try:
            with open(self.makanan_path, 'r', encoding='utf-8') as f:
                makanan_data = json.load(f)
            with open(self.gizi_path, 'r', encoding='utf-8') as f:
                gizi_data = json.load(f)
            with open(self.resep_path, 'r', encoding='utf-8') as f:
                resep_data = json.load(f)

            gizi_dict = {item['nama_bahan']: item for item in gizi_data}
            resep_dict = {item['makanan_id']: item.get('bahan', []) for item in resep_data}

            self.raw_data = {"makanan": makanan_data, "gizi": gizi_data, "resep": resep_data}

            # Parse Data Makanan menjadi Dokumen
            for makanan in makanan_data:
                m_id = makanan.get('id')
                nama = makanan.get('nama_makanan', 'Tanpa Nama')
                kalori = makanan.get('kalori_matang_per_100gr', '-')
                deskripsi = makanan.get('deskripsi', '-')

                # Bangun konteks secara dinamis
                content = f"{nama} adalah hidangan dengan kandungan kalori matang sekitar {kalori} kkal per 100 gram.\n"
                content += f"Deskripsi hidangan: {deskripsi}\n\n"

                bahan_list = resep_dict.get(m_id, [])
                if bahan_list:
                    content += "Bahan-bahan yang digunakan dalam masakan ini beserta estimasi nilai gizi mentah per 100 gram masing-masing bahan adalah:\n"
                    for b_nama in bahan_list:
                        g = gizi_dict.get(b_nama)
                        if g:
                            content += f"- {b_nama}: Kalori {g.get('kalori', 0)} kkal, Lemak {g.get('lemak', 0)}g, Karbohidrat {g.get('karbohidrat', 0)}g, Protein {g.get('protein', 0)}g\n"
                        else:
                            content += f"- {b_nama}\n"

                content += "\nInformasi ini sangat berguna untuk perhitungan asupan gizi dan kalori harian."

                doc = Document(
                    page_content=content,
                    metadata={"type": "makanan", "nama": nama}
                )
                documents.append(doc)

            # (Opsional) Tambahkan dokumen terpisah khusus tentang bahan baku
            for bahan in gizi_data:
                nama_bahan = bahan.get('nama_bahan')
                b_content = f"Bahan Mentah: {nama_bahan}\n"
                b_content += f"Kandungan gizi per 100 gram: Kalori {bahan.get('kalori', 0)} kkal, Lemak {bahan.get('lemak', 0)}g, Karbohidrat {bahan.get('karbohidrat', 0)}g, Protein {bahan.get('protein', 0)}g"
                doc = Document(
                    page_content=b_content,
                    metadata={"type": "bahan", "nama": nama_bahan}
                )
                documents.append(doc)

            if documents:
                self.vector_store = FAISS.from_documents(documents, self.embeddings)
                logger.info(f"Berhasil mengindeks {len(documents)} dokumen RAG dari file terpisah.")
            else:
                logger.warning("Tidak ada dokumen yang ditemukan untuk diindeks.")

        except json.JSONDecodeError as e:
            logger.error(f"File JSON tidak valid: {e}")
        except Exception as e:
            logger.error(f"Gagal memuat RAG: {e}")

    def query(self, question: str, k: int = 3) -> str:
        if self.vector_store:
            try:
                docs = self.vector_store.similarity_search(question, k=k)
                return "\n\n".join([doc.page_content for doc in docs])
            except Exception as e:
                logger.error(f"Vector search gagal: {e}")

        if self.raw_data and self.raw_data.get('makanan'):
            logger.info("Menggunakan fallback raw data.")
            parts = []
            for makanan in self.raw_data.get('makanan', []):
                parts.append(f"Nama: {makanan.get('nama_makanan')}, Deskripsi: {makanan.get('deskripsi')}")
            return "\n".join(parts)

        return ""

# Konstruksi path absolut
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAKANAN_PATH = os.path.join(BASE_DIR, "data", "makanan.json")
GIZI_PATH = os.path.join(BASE_DIR, "data", "gizi_bahan.json")
RESEP_PATH = os.path.join(BASE_DIR, "data", "resep.json")

# Singleton instance
rag_service = RAGService(MAKANAN_PATH, GIZI_PATH, RESEP_PATH)
