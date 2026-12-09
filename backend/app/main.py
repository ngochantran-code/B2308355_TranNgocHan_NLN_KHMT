import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.predict import router as predict_router
from app.api.diseases import router as diseases_router
from app.db.database import init_db
from app.services.inference import inference_service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize SQLite database & load ML models ahead of requests
    logger.info("Khởi động Rice Disease Prediction API...")
    try:
        init_db()
        logger.info("Khởi tạo cơ sở dữ liệu bệnh lúa tại '%s' thành công.", settings.DATABASE_PATH)
    except Exception as e:
        logger.error(f"Khởi tạo cơ sở dữ liệu gặp lỗi: {e}")
    try:
        inference_service.initialize()
        logger.info("Tải các mô hình chẩn đoán thành công.")
    except Exception as e:
        logger.error(f"Khởi tạo mô hình gặp lỗi: {e}")
    yield
    # Shutdown
    logger.info("Đang dừng ứng dụng...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Hệ thống hỗ trợ chẩn đoán bệnh hại lúa đa phương thức (Ảnh + Triệu chứng văn bản) sử dụng Late Fusion.",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(predict_router, prefix=settings.API_V1_STR)
app.include_router(diseases_router, prefix=settings.API_V1_STR)

@app.get("/", summary="Root API")
async def root():
    return {
        "message": "Chào mừng đến với API Chẩn đoán Bệnh Lúa (Rice Disease Prediction API)",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health",
        "classes": f"{settings.API_V1_STR}/classes",
        "diseases": f"{settings.API_V1_STR}/diseases",
        "predict_endpoint": f"{settings.API_V1_STR}/predict"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
