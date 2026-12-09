import base64
import logging
from typing import Optional
from fastapi import APIRouter, Request, HTTPException, status
from app.services.inference import inference_service, HAS_TORCH
from app.services.disease_service import disease_service
from app.models.networks import PredictionResultResponse, HealthResponse
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Rice Disease Prediction"])

@router.post(
    "/predict",
    response_model=PredictionResultResponse,
    summary="Dự đoán bệnh hại lúa qua ảnh và/hoặc mô tả triệu chứng"
)
async def predict_rice_disease(request: Request):
    """
    Dự đoán bệnh hại lúa với 3 chế độ:
    - **Đa phương thức (Multimodal)**: Gửi cả ảnh và mô tả triệu chứng.
    - **Chỉ ảnh (Image Only)**: Chỉ gửi ảnh lá lúa.
    - **Chỉ văn bản (Text Only)**: Chỉ gửi mô tả triệu chứng.
    
    Hỗ trợ cả định dạng `multipart/form-data` và `application/json`.
    """
    content_type = request.headers.get("content-type", "")
    image_bytes: Optional[bytes] = None
    text: Optional[str] = None
    strategy: str = settings.DEFAULT_STRATEGY
    top_k: int = settings.DEFAULT_TOP_K

    if "multipart/form-data" in content_type:
        try:
            form = await request.form()
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Lỗi đọc dữ liệu form: {str(e)}. Hãy chắc chắn đã cài đặt thư viện 'python-multipart'."
            )
        
        file_obj = form.get("image")
        if file_obj and hasattr(file_obj, "read"):
            image_bytes = await file_obj.read()
            if len(image_bytes) == 0:
                image_bytes = None

        raw_text = form.get("text")
        if isinstance(raw_text, str) and raw_text.strip():
            text = raw_text.strip()

        raw_strategy = form.get("strategy")
        if isinstance(raw_strategy, str) and raw_strategy.strip():
            strategy = raw_strategy.strip()

        raw_top_k = form.get("top_k")
        if isinstance(raw_top_k, (str, int)):
            try:
                top_k = int(raw_top_k)
            except (ValueError, TypeError):
                top_k = settings.DEFAULT_TOP_K

    elif "application/json" in content_type:
        try:
            body = await request.json()
        except Exception:
            body = {}
        
        raw_text = body.get("text")
        if isinstance(raw_text, str) and raw_text.strip():
            text = raw_text.strip()

        raw_strategy = body.get("strategy")
        if isinstance(raw_strategy, str) and raw_strategy.strip():
            strategy = raw_strategy.strip()

        try:
            top_k = int(body.get("top_k", settings.DEFAULT_TOP_K))
        except (ValueError, TypeError):
            top_k = settings.DEFAULT_TOP_K
        
        # Support base64 image via JSON if needed
        image_b64 = body.get("image_base64")
        if isinstance(image_b64, str) and image_b64.strip():
            try:
                if "," in image_b64:
                    image_b64 = image_b64.split(",", 1)[1]
                image_bytes = base64.b64decode(image_b64)
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Chuỗi ảnh base64 không hợp lệ: {str(e)}"
                )
    else:
        # Fallback to query params or form
        params = request.query_params
        raw_text = params.get("text")
        if isinstance(raw_text, str) and raw_text.strip():
            text = raw_text.strip()

        raw_strategy = params.get("strategy")
        if isinstance(raw_strategy, str) and raw_strategy.strip():
            strategy = raw_strategy.strip()

        try:
            top_k = int(params.get("top_k", settings.DEFAULT_TOP_K))
        except (ValueError, TypeError):
            top_k = settings.DEFAULT_TOP_K

    cleaned_text = text

    if not image_bytes and not cleaned_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vui lòng cung cấp ít nhất một thông tin: tệp ảnh hoặc mô tả triệu chứng."
        )

    try:
        result = inference_service.predict(
            image_bytes=image_bytes,
            text=cleaned_text,
            strategy=strategy or "weighted",
            top_k=top_k or settings.DEFAULT_TOP_K
        )
        return result
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except RuntimeError as re:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(re)
        )
    except Exception as e:
        logger.exception("Unexpected error in prediction:")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi không xác định trong quá trình xử lý: {str(e)}"
        )

@router.get("/classes", summary="Danh sách các bệnh lúa được hỗ trợ")
async def get_disease_classes():
    """Trả về danh sách 9 bệnh hại lúa và thông tin chi tiết từng loại (đọc từ database)."""
    disease_info_map = disease_service.get_disease_info_map()
    return {
        "classes": list(disease_info_map.keys()) or settings.CLASSES,
        "disease_info": disease_info_map or settings.DISEASE_INFO
    }

@router.get("/health", response_model=HealthResponse, summary="Kiểm tra trạng thái hệ thống")
async def health_check():
    """Kiểm tra tình trạng sẵn sàng của các mô hình và phần cứng GPU/CPU."""
    inference_service.initialize()
    return HealthResponse(
        status="healthy",
        image_model_loaded=inference_service.image_model is not None,
        text_model_loaded=inference_service.text_model is not None,
        fusion_model_loaded=inference_service.gate_model is not None,
        device=inference_service.device
    )
