import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api.endpoints import router as api_router
from app.services.cnn_service import cnn_service
from dotenv import load_dotenv

load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("raso_ai")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Memulai RASO AI Backend...")
    logger.info("📦 Memuat Model CNN...")
    cnn_service.load_model()
    logger.info("✅ RASO AI Backend siap!")
    yield
    # Shutdown
    logger.info("👋 Mematikan RASO AI Backend...")

app = FastAPI(
    title="RASO AI Backend API",
    description="Backend API for RASO AI Multimodal Chatbot - Asisten Kuliner Padang",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS Middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Terjadi kesalahan internal server. Silakan coba lagi."},
    )

app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "Welcome to RASO AI Backend API!"}

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "model_loaded": cnn_service.model is not None,
    }
