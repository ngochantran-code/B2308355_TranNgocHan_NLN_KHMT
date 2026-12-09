"""API quản lý và truy vấn danh mục bệnh hại lúa từ cơ sở dữ liệu SQLite."""
import sqlite3
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from app.db.seed_data import DISCLAIMER
from app.services.disease_service import disease_service

router = APIRouter(prefix="/diseases", tags=["Rice Diseases"])


class DiseaseDetailSection(BaseModel):
    title: str
    text: str


class DiseaseStageSchema(BaseModel):
    name: str
    prevent: List[str] = Field(default_factory=list)
    treat: List[str] = Field(default_factory=list)


class DiseaseImageSchema(BaseModel):
    src: str
    caption: str = ""


class DiseaseCreate(BaseModel):
    key: str
    slug: Optional[str] = None
    icon: str = "🌾"
    name_vi: str
    scientific: str
    summary: str
    short_cause: str = ""
    short_symptoms: str = ""
    short_treatment: str = ""
    show_on_home: bool = True
    display_order: int = 0
    meta: Dict[str, Any] = Field(default_factory=dict)
    detail: List[DiseaseDetailSection] = Field(default_factory=list)
    causes: List[str] = Field(default_factory=list)
    symptoms: List[str] = Field(default_factory=list)
    conditions: List[str] = Field(default_factory=list)
    stages: List[DiseaseStageSchema] = Field(default_factory=list)
    images: List[DiseaseImageSchema] = Field(default_factory=list)


class DiseaseUpdate(BaseModel):
    key: Optional[str] = None
    slug: Optional[str] = None
    icon: Optional[str] = None
    name_vi: Optional[str] = None
    scientific: Optional[str] = None
    summary: Optional[str] = None
    short_cause: Optional[str] = None
    short_symptoms: Optional[str] = None
    short_treatment: Optional[str] = None
    show_on_home: Optional[bool] = None
    display_order: Optional[int] = None
    meta: Optional[Dict[str, Any]] = None
    detail: Optional[List[DiseaseDetailSection]] = None
    causes: Optional[List[str]] = None
    symptoms: Optional[List[str]] = None
    conditions: Optional[List[str]] = None
    stages: Optional[List[DiseaseStageSchema]] = None
    images: Optional[List[DiseaseImageSchema]] = None


class DiseaseResponse(DiseaseCreate):
    id: int
    slug: str
    disclaimer: str = DISCLAIMER


class DiseaseListResponse(BaseModel):
    disclaimer: str
    total: int
    items: List[DiseaseResponse]


@router.get("", response_model=DiseaseListResponse, summary="Lấy danh sách bệnh hại lúa từ database")
async def list_diseases(
    home_only: bool = Query(False, description="Chỉ lấy các bệnh hiển thị trên trang chủ (không gồm lúa khỏe)")
):
    items = disease_service.list_diseases(home_only=home_only)
    return {
        "disclaimer": DISCLAIMER,
        "total": len(items),
        "items": items,
    }


@router.get("/{identifier}", response_model=DiseaseResponse, summary="Lấy thông tin chi tiết một bệnh theo slug hoặc key")
async def get_disease(identifier: str):
    disease = disease_service.get_disease(identifier)
    if disease is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy bệnh '{identifier}' trong cơ sở dữ liệu.",
        )
    return disease


@router.post("", response_model=DiseaseResponse, status_code=status.HTTP_201_CREATED, summary="Thêm mới một bệnh vào database")
async def create_disease(payload: DiseaseCreate):
    try:
        return disease_service.create_disease(payload.model_dump())
    except sqlite3.IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Bệnh với key hoặc slug này đã tồn tại: {e}",
        )


@router.put("/{identifier}", response_model=DiseaseResponse, summary="Cập nhật thông tin một bệnh trong database")
async def update_disease(identifier: str, payload: DiseaseUpdate):
    try:
        updated = disease_service.update_disease(identifier, payload.model_dump(exclude_unset=True))
    except sqlite3.IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Xung đột dữ liệu (trùng key hoặc slug): {e}",
        )
    if updated is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy bệnh '{identifier}' để cập nhật.",
        )
    return updated


@router.delete("/{identifier}", summary="Xóa một bệnh khỏi database")
async def delete_disease(identifier: str):
    deleted = disease_service.delete_disease(identifier)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Không tìm thấy bệnh '{identifier}' để xóa.",
        )
    return {"deleted": True, "identifier": identifier}
