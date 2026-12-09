from typing import List, Optional
from pydantic import BaseModel
import torch
import torch.nn as nn
from torchvision import models


class ImageNet(nn.Module):
    """EfficientNet-B0 backbone with custom classification head for rice disease."""
    def __init__(self, n: int, pretrained: bool = False):
        super().__init__()
        weights = models.EfficientNet_B0_Weights.DEFAULT if pretrained else None
        self.encoder = models.efficientnet_b0(weights=weights)
        dim = self.encoder.classifier[1].in_features
        self.encoder.classifier = nn.Identity()
        self.head = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(dim, n)
        )

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        return self.head(self.encoder(images))


class GatedFusion(nn.Module):
    """Learnable gating mechanism between image and text branches."""
    def __init__(self, num_classes: int, hidden: int = 16):
        super().__init__()
        self.gate = nn.Sequential(
            nn.Linear(2 * num_classes, hidden),
            nn.ReLU(),
            nn.Linear(hidden, 1),
            nn.Sigmoid(),
        )

    def forward(self, image_prob: torch.Tensor, text_prob: torch.Tensor):
        features = torch.cat([image_prob, text_prob], dim=1)
        image_weight = self.gate(features)
        fused_prob = image_weight * image_prob + (1 - image_weight) * text_prob
        return fused_prob, image_weight.squeeze(1)


# Pydantic Schemas for API
class TopKItem(BaseModel):
    label: str
    probability: float
    percentage: float
    name_vi: Optional[str] = None


class DiseaseStageItem(BaseModel):
    name: str
    prevent: List[str] = []
    treat: List[str] = []


class DiseaseDetail(BaseModel):
    slug: Optional[str] = None
    name_vi: str
    scientific: Optional[str] = None
    cause: str
    symptoms: str
    treatment: str
    causes: List[str] = []
    symptoms_list: List[str] = []
    conditions: List[str] = []
    stages: List[DiseaseStageItem] = []


class PredictionResultResponse(BaseModel):
    success: bool = True
    prediction: str
    name_vi: Optional[str] = None
    scientific: Optional[str] = None
    confidence: float
    mode: str
    fusion_strategy: Optional[str] = None
    fusion_alpha: Optional[float] = None
    image_top1: Optional[str] = None
    image_top1_vi: Optional[str] = None
    text_top1: Optional[str] = None
    text_top1_vi: Optional[str] = None
    top_k: List[TopKItem]
    disease_info: Optional[DiseaseDetail] = None
    is_uncertain: bool = False
    warning_message: Optional[str] = None
    recommendation: Optional[str] = None
    auto_selected_reason: Optional[str] = None
    strategy_comparison: Optional[dict] = None
    preprocess_info: Optional[dict] = None


class HealthResponse(BaseModel):
    status: str
    image_model_loaded: bool
    text_model_loaded: bool
    fusion_model_loaded: bool
    device: str
