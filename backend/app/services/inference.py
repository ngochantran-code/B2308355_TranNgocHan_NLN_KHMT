import io
import os
import base64
import json
import re
import unicodedata
import logging
from typing import Optional, Dict, Any
from PIL import Image, ImageOps
import numpy as np
import warnings

# Suppress harmless sklearn unpickling warnings
try:
    from sklearn.exceptions import InconsistentVersionWarning
    warnings.filterwarnings("ignore", category=InconsistentVersionWarning)
except ImportError:
    pass

from app.core.config import settings
from app.services.preprocess import crop_lesion_region, get_yolo_segmenter
from app.services.disease_service import disease_service

logger = logging.getLogger(__name__)

# Check torch availability
try:
    import torch
    import torch.nn as nn
    from torchvision import models, transforms
    from app.models.networks import ImageNet, GatedFusion
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    logger.warning("Torch/Torchvision not found. Neural network branch disabled until installed.")

import joblib


class InferenceService:
    def __init__(self):
        self.device = "cuda" if (HAS_TORCH and torch.cuda.is_available()) else "cpu"
        self.classes = settings.CLASSES
        self.image_model = None
        self.image_encoder = None
        self.image_classifier = None
        self.yolo_segmenter = None
        self.image_cfg = None
        self.text_model = None
        self.gate_model = None
        self.calibration = {
            "image_temperature": settings.IMAGE_TEMPERATURE,
            "text_temperature": settings.TEXT_TEMPERATURE,
            "fixed_alpha": 0.85,
            "fusion_alpha": settings.FUSION_ALPHA
        }
        self.selected_strategy = settings.DEFAULT_STRATEGY
        self.transform = None
        self.img_size = settings.IMG_SIZE
        self._is_initialized = False

    def initialize(self):
        """Loads all available artifacts from disk."""
        if self._is_initialized:
            return

        logger.info("Initializing Inference Service...")
        if settings.TORCH_CACHE_DIR.is_dir():
            os.environ.setdefault("TORCH_HOME", str(settings.TORCH_CACHE_DIR))
        settings.YOLO_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("YOLO_CONFIG_DIR", str(settings.YOLO_CONFIG_DIR))

        # 1. Load Text Branch (Scikit-Learn TF-IDF + Calibrated LinearSVC)
        if settings.TEXT_MODEL_PATH.exists():
            try:
                text_artifact = joblib.load(settings.TEXT_MODEL_PATH)
                if isinstance(text_artifact, dict) and "model" in text_artifact:
                    self.text_model = text_artifact["model"]
                    if "classes" in text_artifact:
                        self.classes = list(text_artifact["classes"])
                else:
                    self.text_model = text_artifact
                logger.info("Text model loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load text model: {e}")
        else:
            logger.warning(f"Text model file not found at {settings.TEXT_MODEL_PATH}")

        # 2. Load Image & Fusion Branches
        if HAS_TORCH:
            # Load Fusion Config
            if settings.FUSION_CONFIG_PATH.exists():
                try:
                    with open(settings.FUSION_CONFIG_PATH, "r", encoding="utf-8") as f:
                        f_cfg = json.load(f)
                    if "classes" in f_cfg:
                        self.classes = f_cfg["classes"]
                    if "calibration" in f_cfg:
                        self.calibration = f_cfg["calibration"]
                    self.calibration["image_temperature"] = settings.IMAGE_TEMPERATURE
                    self.calibration["fusion_alpha"] = settings.FUSION_ALPHA
                    self.selected_strategy = settings.DEFAULT_STRATEGY
                except Exception as e:
                    logger.error(f"Error loading fusion config: {e}")

            # 2a. Load YOLO11s-seg (`artifacts/image/best.pt`) + EfficientNet-B0 + LogisticRegression (`efficientnet_logistic_classifier.joblib`)
            self.yolo_segmenter = get_yolo_segmenter()

            if settings.IMAGE_CLASSIFIER_PATH.exists():
                try:
                    clf_artifact = joblib.load(settings.IMAGE_CLASSIFIER_PATH)
                    if isinstance(clf_artifact, dict) and "model" in clf_artifact:
                        self.image_classifier = clf_artifact["model"]
                    else:
                        self.image_classifier = clf_artifact

                    encoder = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
                    encoder.classifier = nn.Identity()
                    encoder.to(self.device).eval()
                    self.image_encoder = encoder
                    self.image_model = encoder

                    self.img_size = settings.IMG_SIZE
                    self.transform = transforms.Compose([
                        transforms.ToTensor(),
                        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
                    ])
                    logger.info(
                        "Loaded YOLO11s-seg (%s) + EfficientNet-B0 + LogisticRegression (%s) successfully.",
                        settings.IMAGE_MODEL_PATH.name,
                        settings.IMAGE_CLASSIFIER_PATH.name,
                    )
                except Exception as e:
                    logger.error(f"Failed to load EfficientNet + LogisticRegression branch: {e}")
            elif settings.IMAGE_MODEL_PATH.exists():
                # Fallback tương thích ngược cho checkpoint ImageNet cũ nếu không có file .joblib
                try:
                    checkpoint = torch.load(
                        settings.IMAGE_MODEL_PATH,
                        map_location="cpu",
                        weights_only=False
                    )
                    if isinstance(checkpoint, dict) and isinstance(checkpoint.get("model"), dict):
                        cfg = checkpoint.get("config", {})
                        self.image_cfg = cfg
                        img_size = cfg.get("img_size", settings.IMG_SIZE)

                        model = ImageNet(len(self.classes), pretrained=False)
                        model.load_state_dict(checkpoint["model"])
                        model.to(self.device).eval()
                        self.image_model = model
                        self.img_size = img_size
                        self.transform = transforms.Compose([
                            transforms.ToTensor(),
                            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
                        ])
                        logger.info("Legacy ImageNet checkpoint loaded successfully.")
                except Exception as e:
                    logger.error(f"Failed to load legacy image checkpoint: {e}")

            # Load Gate Model
            if settings.FUSION_MODEL_PATH.exists():
                try:
                    saved_gate = torch.load(
                        settings.FUSION_MODEL_PATH,
                        map_location="cpu",
                        weights_only=True
                    )
                    hidden = saved_gate.get("hidden", 16)
                    gate = GatedFusion(len(self.classes), hidden=hidden)
                    gate.load_state_dict(saved_gate["state_dict"])
                    gate.to(self.device).eval()
                    self.gate_model = gate
                    logger.info("Gated fusion model loaded successfully.")
                except Exception as e:
                    logger.error(f"Failed to load gate model: {e}")
            else:
                logger.warning(f"Gate model file not found at {settings.FUSION_MODEL_PATH}")

        self._is_initialized = True

    @staticmethod
    def normalize_text(text: str) -> str:
        """Standardize text representation for SVM model."""
        if not text:
            return ""
        norm = unicodedata.normalize("NFKC", str(text))
        return re.sub(r"\s+", " ", norm).strip().lower()

    def _align_classifier_probs(self, raw_probs_2d: np.ndarray) -> np.ndarray:
        """Căn chỉnh cột xác suất của LogisticRegression khớp đúng thứ tự `self.classes`."""
        n_samples = raw_probs_2d.shape[0]
        n_classes = len(self.classes)
        aligned = np.zeros((n_samples, n_classes), dtype=np.float64)
        clf_classes = list(getattr(self.image_classifier, "classes_", range(raw_probs_2d.shape[1])))

        for col_idx, cls_val in enumerate(clf_classes):
            if isinstance(cls_val, (int, np.integer)):
                target_idx = int(cls_val)
                if 0 <= target_idx < n_classes:
                    aligned[:, target_idx] = raw_probs_2d[:, col_idx]
            else:
                cls_str = str(cls_val).strip()
                if cls_str in self.classes:
                    aligned[:, self.classes.index(cls_str)] = raw_probs_2d[:, col_idx]

        row_sums = aligned.sum(axis=1, keepdims=True)
        row_sums[row_sums <= 0] = 1.0
        return aligned / row_sums

    def predict(
        self,
        image_bytes: Optional[bytes] = None,
        text: Optional[str] = None,
        strategy: Optional[str] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Multimodal Late Fusion Prediction:
        - Image branch: YOLO11s-seg (`best.pt`) segmentation + EfficientNet-B0 (`1280`-dim) + LogisticRegression (`efficientnet_logistic_classifier.joblib`).
        - Text branch: TF-IDF + Calibrated LinearSVC.
        - Multimodal: Combines probabilities via 'auto', 'weighted', 'gated', or 'average'.
        """
        self.initialize()

        has_image = image_bytes is not None and len(image_bytes) > 0
        has_text = text is not None and len(str(text).strip()) > 0

        if not has_image and not has_text:
            raise ValueError("Vui lòng cung cấp hình ảnh lá lúa hoặc mô tả triệu chứng bệnh.")

        strategy = strategy or self.selected_strategy
        if strategy not in ["auto", "weighted", "gated", "average"]:
            strategy = "auto"

        probs: Dict[str, Any] = {}
        preprocess_info = None

        # 1. Image Inference (YOLO11s-seg ROI + EfficientNet-B0 + LogisticRegression)
        if has_image:
            if not HAS_TORCH or self.image_model is None or self.transform is None:
                raise RuntimeError("Mô hình xử lý ảnh hoặc bộ tiền xử lý chưa sẵn sàng.")

            try:
                with Image.open(io.BytesIO(image_bytes)) as pil_img:
                    rgb_img = ImageOps.exif_transpose(pil_img).convert("RGB")
                    # Bước 1a: Tách vùng lá/vết bệnh bằng YOLO11s-seg (best.pt) hoặc dự phòng HSV
                    crop = crop_lesion_region(rgb_img, self.img_size)
                    preview_buffer = io.BytesIO()
                    crop.raw_crop.save(preview_buffer, format="JPEG", quality=92)
                    preprocess_info = {
                        "preview_base64": "data:image/jpeg;base64," + base64.b64encode(preview_buffer.getvalue()).decode("ascii"),
                        "method": crop.method,
                        "box": list(crop.box),
                        "original_size": list(rgb_img.size),
                        "crop_size": list(crop.raw_crop.size),
                        "model_input_size": [self.img_size, self.img_size],
                    }
                    full_resized = rgb_img.resize((self.img_size, self.img_size), Image.Resampling.BICUBIC)
                    # Hai góc nhìn này thuộc suy luận backend (ROI và toàn cảnh), không phải bước fit Logistic Regression trong src/image.py.
                    tensor_lesion = self.transform(crop.image)
                    tensor_context = self.transform(full_resized)
                    batch_imgs = torch.stack([tensor_lesion, tensor_context], dim=0).to(self.device)

                if self.image_encoder is not None and self.image_classifier is not None:
                    with torch.inference_mode():
                        feats = self.image_encoder(batch_imgs).float().cpu().numpy()
                    lr_raw = self.image_classifier.predict_proba(feats)
                    lr_aligned = self._align_classifier_probs(lr_raw)
                    # Trộn xác suất ROI/toàn cảnh theo trọng số cấu hình của backend.
                    eff_lr_prob = 0.65 * lr_aligned[0] + 0.35 * lr_aligned[1]

                    if crop.yolo_probs is not None:
                        yolo_arr = np.asarray(crop.yolo_probs, dtype=np.float64)
                        if int(yolo_arr.argmax()) == int(eff_lr_prob.argmax()):
                            combined_img = 0.50 * yolo_arr + 0.50 * eff_lr_prob
                        else:
                            combined_img = 0.30 * yolo_arr + 0.70 * eff_lr_prob
                    else:
                        combined_img = eff_lr_prob

                    combined_img = np.clip(combined_img, 1e-7, None)
                    combined_img = combined_img / float(combined_img.sum())
                    probs["image"] = torch.tensor(combined_img, dtype=torch.float32)
                else:
                    with torch.inference_mode():
                        batch_logits = self.image_model(batch_imgs).float().cpu()
                        logits = 0.70 * batch_logits[0] + 0.30 * batch_logits[1]
                        temp = self.calibration.get("image_temperature", 1.25)
                        probs["image"] = (logits / temp).softmax(-1)
            except Exception as e:
                logger.exception("Lỗi khi xử lý hình ảnh:")
                raise RuntimeError(f"Lỗi phân tích hình ảnh: {str(e)}")

        # 2. Text Inference
        if has_text:
            if self.text_model is None:
                raise RuntimeError("Mô hình xử lý triệu chứng văn bản chưa sẵn sàng.")

            try:
                clean_text = self.normalize_text(str(text))
                text_prob_raw = self.text_model.predict_proba([clean_text])[0]
                model_classes = list(self.text_model.classes_)

                aligned_probs = []
                for label in self.classes:
                    if label in model_classes:
                        idx = model_classes.index(label)
                        aligned_probs.append(float(text_prob_raw[idx]))
                    else:
                        aligned_probs.append(0.0)

                total_sum = sum(aligned_probs)
                if total_sum > 0:
                    aligned_probs = [p / total_sum for p in aligned_probs]

                if HAS_TORCH:
                    probs["text"] = torch.tensor(aligned_probs, dtype=torch.float32)
                else:
                    probs["text"] = aligned_probs
            except Exception as e:
                logger.exception("Lỗi khi xử lý văn bản:")
                raise RuntimeError(f"Lỗi phân tích văn bản triệu chứng: {str(e)}")

        # 3. Late Fusion Calculation (Tự động quyết định thuật toán tối ưu)
        # Cần bảo đảm artifact Gate tương thích với checkpoint hiện tại của hai nhánh.
        fusion_alpha = None
        chosen_strategy = None
        auto_selected_reason = None
        strategy_comparison = None

        if has_image and has_text:
            p_img = probs["image"].clamp_min(1e-7)
            p_txt = probs["text"].clamp_min(1e-7)
            max_ent = float(torch.log(torch.tensor(float(len(self.classes)))))
            ent_img = float(-(p_img * p_img.log()).sum()) / max_ent
            ent_txt = float(-(p_txt * p_txt.log()).sum()) / max_ent
            cert_img = max(0.05, 1.0 - ent_img)
            cert_txt = max(0.05, 1.0 - ent_txt)
            alpha_val = cert_img / (cert_img + cert_txt)

            linear_mix = alpha_val * p_img + (1.0 - alpha_val) * p_txt
            geom_mix = torch.sqrt(p_img * p_txt)
            geom_mix = geom_mix / geom_mix.sum().clamp_min(1e-7)
            if int(p_img.argmax()) == int(p_txt.argmax()):
                weighted_tensor = 0.55 * linear_mix + 0.45 * geom_mix
            else:
                weighted_tensor = linear_mix
            weighted_tensor = weighted_tensor / weighted_tensor.sum().clamp_min(1e-7)
            weighted_max = float(weighted_tensor.max())

            gated_tensor = None
            gated_max = -1.0
            gate_weight_val = None

            if self.gate_model is not None:
                with torch.inference_mode():
                    fused_out, weight_out = self.gate_model(
                        probs["image"].unsqueeze(0).to(self.device),
                        probs["text"].unsqueeze(0).to(self.device)
                    )
                    gated_tensor = fused_out[0].cpu()
                    gate_weight_val = float(weight_out[0].cpu())
                    gated_max = float(gated_tensor.max())

            strategy_comparison = {
                "weighted_confidence": round(weighted_max, 4),
                "gated_confidence": round(gated_max, 4) if gated_tensor is not None else None
            }

            req_strategy = (strategy or "auto").lower()
            if req_strategy == "auto":
                if gated_tensor is not None and gated_max >= weighted_max:
                    final_tensor = gated_tensor
                    fusion_alpha = gate_weight_val
                    chosen_strategy = "gated"
                    auto_selected_reason = (
                        f"Máy tự động chọn Gated Neural Fusion vì cho độ tin cậy cao hơn "
                        f"({round(gated_max * 100, 1)}% so với {round(weighted_max * 100, 1)}% của Weighted)."
                    )
                else:
                    final_tensor = weighted_tensor
                    fusion_alpha = alpha_val
                    chosen_strategy = "weighted"
                    auto_selected_reason = (
                        f"Máy tự động chọn Weighted Late Fusion vì cho độ tin cậy cao hơn "
                        f"({round(weighted_max * 100, 1)}% so với {round(gated_max * 100, 1)}% của Gated)."
                    )
            elif req_strategy == "gated" and gated_tensor is not None:
                final_tensor = gated_tensor
                fusion_alpha = gate_weight_val
                chosen_strategy = "gated"
                auto_selected_reason = "Chạy theo chỉ định thủ công: Gated Neural Fusion."
            elif req_strategy == "average":
                final_tensor = 0.5 * probs["image"] + 0.5 * probs["text"]
                fusion_alpha = 0.5
                chosen_strategy = "average"
                auto_selected_reason = "Chạy theo chỉ định thủ công: Average Fusion."
            else:
                final_tensor = weighted_tensor
                fusion_alpha = alpha_val
                chosen_strategy = "weighted"
                auto_selected_reason = "Chạy theo chỉ định thủ công: Weighted Late Fusion."

            mode = f"image+text_{chosen_strategy}"
            final_scores = final_tensor.tolist()
        elif has_image:
            mode = "image_only"
            final_scores = probs["image"].tolist()
        else:
            mode = "text_only"
            final_scores = probs["text"].tolist() if HAS_TORCH else probs["text"]

        # 4. Extract Top-K and Prediction
        scored_classes = [
            {"label": cls_name, "probability": float(score)}
            for cls_name, score in zip(self.classes, final_scores)
        ]
        scored_classes.sort(key=lambda x: x["probability"], reverse=True)

        disease_info_map = disease_service.get_disease_info_map() or settings.DISEASE_INFO
        k = min(top_k, len(scored_classes))
        top_k_results = []
        for item in scored_classes[:k]:
            prob = max(0.0, min(1.0, item["probability"]))
            info = disease_info_map.get(item["label"], {})
            top_k_results.append({
                "label": item["label"],
                "probability": round(prob, 4),
                "percentage": round(prob * 100, 2),
                "name_vi": info.get("name_vi", item["label"])
            })

        best_label = top_k_results[0]["label"]
        disease_info = disease_info_map.get(best_label)

        image_top1 = None
        image_top1_vi = None
        if has_image and HAS_TORCH:
            img_idx = int(probs["image"].argmax())
            image_top1 = self.classes[img_idx]
            image_top1_vi = disease_info_map.get(image_top1, {}).get("name_vi", image_top1)

        text_top1 = None
        text_top1_vi = None
        if has_text:
            if HAS_TORCH:
                txt_idx = int(probs["text"].argmax())
                text_top1 = self.classes[txt_idx]
            else:
                txt_idx = int(max(range(len(probs["text"])), key=lambda i: probs["text"][i]))
                text_top1 = self.classes[txt_idx]
            text_top1_vi = disease_info_map.get(text_top1, {}).get("name_vi", text_top1)

        top1_prob = top_k_results[0]["probability"]
        top2_prob = top_k_results[1]["probability"] if len(top_k_results) > 1 else 0.0
        margin = top1_prob - top2_prob

        is_uncertain = False
        warning_message = None
        recommendation = None

        CONFIDENCE_THRESHOLD = 0.50
        MARGIN_THRESHOLD = 0.12

        if top1_prob < CONFIDENCE_THRESHOLD:
            is_uncertain = True
            warning_message = (
                f"Độ tin cậy hiện tại chỉ đạt {round(top1_prob * 100, 1)}% (dưới ngưỡng tối thiểu 50%). "
                "Hình ảnh có thể bị mờ, chụp quá xa vết bệnh, hoặc triệu chứng trên lá chưa đủ rõ ràng."
            )
            recommendation = (
                "Khuyến nghị: Chụp cận cảnh vào vết bệnh (khoảng cách 10-20cm, đủ ánh sáng), "
                "hoặc nhập thêm mô tả triệu chứng văn bản để kích hoạt Hợp nhất Đa phương thức (Multimodal Fusion)."
            )
        elif margin < MARGIN_THRESHOLD:
            is_uncertain = True
            alt_label = top_k_results[1].get("name_vi", top_k_results[1]["label"])
            warning_message = (
                f"Mô hình đang phân vân giữa 2 bệnh có triệu chứng tương đồng: "
                f"'{disease_info.get('name_vi', best_label) if disease_info else best_label}' ({round(top1_prob * 100, 1)}%) "
                f"và '{alt_label}' ({round(top2_prob * 100, 1)}%)."
            )
            recommendation = (
                "Khuyến nghị: Quan sát thêm vị trí lây lan (lá già, lá non hay bẹ lá) "
                "và bổ sung mô tả triệu chứng để phân biệt chính xác hơn."
            )

        return {
            "success": True,
            "prediction": best_label,
            "name_vi": disease_info.get("name_vi", best_label) if disease_info else best_label,
            "scientific": disease_info.get("scientific") if disease_info else None,
            "confidence": top1_prob,
            "mode": mode,
            "fusion_strategy": chosen_strategy,
            "fusion_alpha": round(fusion_alpha, 4) if fusion_alpha is not None else None,
            "image_top1": image_top1,
            "image_top1_vi": image_top1_vi,
            "text_top1": text_top1,
            "text_top1_vi": text_top1_vi,
            "top_k": top_k_results,
            "disease_info": disease_info,
            "is_uncertain": is_uncertain,
            "warning_message": warning_message,
            "recommendation": recommendation,
            "auto_selected_reason": auto_selected_reason,
            "preprocess_info": preprocess_info,
            "strategy_comparison": strategy_comparison
        }


# Global singleton service
inference_service = InferenceService()
