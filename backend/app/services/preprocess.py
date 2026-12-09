"""Tiền xử lý ảnh upload bằng mô hình phân vùng YOLO11s-seg (`best.pt`):
- Phát hiện và tách đúng vùng lá/vết bệnh từ ảnh thực tế, vẽ đường viền phân vùng trực quan cho giao diện.
- Trích xuất phân phối xác suất phụ trợ từ nhánh YOLO11s-seg (9 lớp bệnh).
- Tự động dự phòng (fallback) sang thuật toán mật độ & tương phản HSV khi ảnh cận cảnh không khớp khung YOLO.
"""
import logging
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from app.core.config import settings

logger = logging.getLogger(__name__)

ANALYSIS_MAX_SIDE = 320
MIN_LESION_FRACTION = 0.0015
MIN_LEAF_FRACTION = 0.03
MIN_CROP_PIXELS = 48
YOLO_CONF_THRESHOLD = 0.15

YOLO_RAW_TO_CANONICAL: Dict[str, str] = {
    "bacterialleaf blight": "Bacterial Leaf Blight",
    "bacterial leaf blight": "Bacterial Leaf Blight",
    "bakanae": "Bakanae Disease",
    "bakanae disease": "Bakanae Disease",
    "blast": "Blast",
    "brown spot": "Brown Spot",
    "false smut": "False Smut",
    "healthy": "Healthy",
    "leafscald": "Leaf Scald",
    "leaf scald": "Leaf Scald",
    "narrowbrown spot": "Narrow Brown Spot",
    "narrow brown spot": "Narrow Brown Spot",
    "sheathblight": "Sheath Blight",
    "sheath blight": "Sheath Blight",
}

_yolo_segmenter: Any = None
_yolo_load_attempted: bool = False


@dataclass
class CropResult:
    image: Image.Image                      # Ảnh vùng bệnh sạch đã resize về kích thước mô hình (224x224)
    raw_crop: Image.Image                   # Ảnh vùng bệnh hiển thị giao diện (kèm viền phân vùng YOLO nếu có)
    method: str                             # 'yolo11s-seg' | 'lesion' | 'leaf' | 'center'
    box: Tuple[int, int, int, int]          # (x0, y0, x1, y1) theo tọa độ ảnh gốc
    yolo_probs: Optional[List[float]] = None  # Xác suất 9 lớp từ YOLO11s-seg theo đúng thứ tự settings.CLASSES


def get_yolo_segmenter() -> Any:
    """Khởi tạo và giữ singleton mô hình phân vùng YOLO11s-seg từ `artifacts/image/best.pt`."""
    global _yolo_segmenter, _yolo_load_attempted
    if _yolo_segmenter is not None:
        return _yolo_segmenter
    if _yolo_load_attempted:
        return None

    _yolo_load_attempted = True
    if not settings.IMAGE_MODEL_PATH.is_file():
        logger.warning("Không tìm thấy YOLO checkpoint tại %s", settings.IMAGE_MODEL_PATH)
        return None

    try:
        settings.YOLO_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        os.environ.setdefault("YOLO_CONFIG_DIR", str(settings.YOLO_CONFIG_DIR))
        from ultralytics import YOLO

        _yolo_segmenter = YOLO(str(settings.IMAGE_MODEL_PATH))
        logger.info("Đã nạp mô hình phân vùng YOLO11s-seg từ %s", settings.IMAGE_MODEL_PATH)
    except Exception as exc:
        logger.warning("Không thể nạp YOLO11s-seg (%s), chuyển sang chế độ HSV dự phòng.", exc)
        _yolo_segmenter = None
    return _yolo_segmenter


def _map_yolo_class_index(yolo_names: Dict[int, str], cls_idx: int) -> Optional[int]:
    """Ánh xạ chỉ số lớp của YOLO sang chỉ số tương ứng trong `settings.CLASSES`."""
    raw_name = str(yolo_names.get(cls_idx, "")).strip().lower()
    canonical = YOLO_RAW_TO_CANONICAL.get(raw_name)
    if canonical and canonical in settings.CLASSES:
        return settings.CLASSES.index(canonical)
    if 0 <= cls_idx < len(settings.CLASSES):
        return cls_idx
    return None


def _build_calibrated_yolo_probs(
    cls_indices: List[int],
    confs: List[float],
    yolo_names: Dict[int, str],
) -> Optional[List[float]]:
    """Chuyển độ tự tin phát hiện của YOLO thành phân phối xác suất 9 lớp mượt, không thổi phồng ca yếu."""
    n_classes = len(settings.CLASSES)
    raw_scores = np.zeros(n_classes, dtype=np.float64)

    for c_idx, conf in zip(cls_indices, confs):
        mapped = _map_yolo_class_index(yolo_names, int(c_idx))
        if mapped is not None:
            raw_scores[mapped] = max(raw_scores[mapped], float(conf))

    max_score = float(raw_scores.max())
    if max_score <= 0.0:
        return None

    total = float(raw_scores.sum())
    if total < 1.0:
        # Giữ nguyên độ tin cậy thực của YOLO cho các lớp phát hiện được,
        # phần xác suất chưa chắc chắn còn lại chia đều cho các lớp chưa phát hiện.
        zero_mask = raw_scores == 0.0
        n_zero = int(zero_mask.sum())
        if n_zero > 0:
            raw_scores[zero_mask] = (1.0 - total) / float(n_zero)
        else:
            raw_scores = raw_scores / total
    else:
        raw_scores = (raw_scores + 1e-3) / float((raw_scores + 1e-3).sum())

    return [float(v) for v in raw_scores]


def _render_segmented_preview(crop_rgb: np.ndarray, crop_mask: np.ndarray) -> Image.Image:
    """Làm dịu nhẹ vùng nền ngoài mặt nạ và vẽ đường viền xanh lá nổi bật quanh vùng lá bệnh."""
    if crop_mask.shape[:2] != crop_rgb.shape[:2] or int(crop_mask.sum()) == 0:
        return Image.fromarray(crop_rgb, mode="RGB")

    vis = crop_rgb.astype(np.float32)
    outside = ~crop_mask
    vis[outside] = vis[outside] * 0.45

    eroded = ndi.binary_erosion(crop_mask, iterations=2)
    border = crop_mask & (~eroded)
    vis[border] = np.array([34.0, 197.0, 94.0], dtype=np.float32)
    return Image.fromarray(np.clip(vis, 0, 255).astype(np.uint8), mode="RGB")


def _try_yolo_crop(rgb: Image.Image, size: int) -> Optional[CropResult]:
    """Chạy YOLO11s-seg tách vùng lá/vết bệnh chính và sinh ảnh preview + xác suất phụ trợ."""
    yolo = get_yolo_segmenter()
    if yolo is None:
        return None

    try:
        results = yolo.predict(rgb, imgsz=size, conf=YOLO_CONF_THRESHOLD, verbose=False)
        if not results:
            return None
        res = results[0]
        if res.boxes is None or len(res.boxes) == 0:
            return None

        width, height = rgb.size
        confs = [float(v) for v in res.boxes.conf.cpu().tolist()]
        cls_list = [int(v) for v in res.boxes.cls.cpu().tolist()]
        top_idx = int(np.argmax(confs))

        x0_f, y0_f, x1_f, y1_f = [float(v) for v in res.boxes.xyxy[top_idx].cpu().tolist()]
        bw, bh = x1_f - x0_f, y1_f - y0_f
        pad_x = max(4.0, bw * 0.04)
        pad_y = max(4.0, bh * 0.04)

        x0 = max(0, int(round(x0_f - pad_x)))
        y0 = max(0, int(round(y0_f - pad_y)))
        x1 = min(width, max(x0 + 1, int(round(x1_f + pad_x))))
        y1 = min(height, max(y0 + 1, int(round(y1_f + pad_y))))

        clean_crop = rgb.crop((x0, y0, x1, y1))
        resized = clean_crop.resize((size, size), Image.Resampling.BICUBIC)

        preview_crop = clean_crop
        if res.masks is not None and len(res.masks) > top_idx:
            mask_small = (res.masks.data[top_idx].cpu().numpy() > 0.5).astype(np.uint8) * 255
            mask_full = Image.fromarray(mask_small, mode="L").resize((width, height), Image.Resampling.NEAREST)
            crop_mask = np.asarray(mask_full.crop((x0, y0, x1, y1)), dtype=np.uint8) > 0
            preview_crop = _render_segmented_preview(np.asarray(clean_crop, dtype=np.uint8), crop_mask)

        yolo_names = getattr(res, "names", None) or getattr(yolo, "names", {})
        yolo_probs = _build_calibrated_yolo_probs(cls_list, confs, yolo_names)

        return CropResult(
            image=resized,
            raw_crop=preview_crop,
            method="yolo11s-seg",
            box=(x0, y0, x1, y1),
            yolo_probs=yolo_probs,
        )
    except Exception as exc:
        logger.warning("YOLO11s-seg gặp lỗi khi cắt vùng bệnh (%s), dùng HSV dự phòng.", exc)
        return None


def _leaf_mask(hsv: np.ndarray) -> np.ndarray:
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return (h >= 44) & (h <= 118) & (s >= 42) & (v >= 38)


def _largest_components(mask: np.ndarray, keep_ratio: float = 0.25) -> np.ndarray:
    labels, n = ndi.label(mask)
    if n == 0:
        return mask
    sizes = ndi.sum(mask, labels, index=np.arange(1, n + 1))
    keep = np.flatnonzero(sizes >= max(sizes.max() * keep_ratio, 1)) + 1
    return np.isin(labels, keep)


def _bbox(mask: np.ndarray) -> Optional[Tuple[int, int, int, int]]:
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def locate_region(image: Image.Image) -> Tuple[str, Tuple[int, int, int, int]]:
    """Thuật toán dự phòng: tìm hộp bao sát vùng vết bệnh có mật độ và độ tương phản cao nhất trên lá."""
    width, height = image.size
    scale = min(1.0, ANALYSIS_MAX_SIDE / max(width, height))
    small = image.resize(
        (max(1, int(width * scale)), max(1, int(height * scale))),
        Image.Resampling.BILINEAR,
    )
    sw, sh = small.size
    hsv = np.asarray(small.convert("HSV"), dtype=np.float32)
    H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]

    leaf = ndi.binary_opening(_leaf_mask(hsv), iterations=1)
    area = float(sw * sh)

    def center_box() -> Tuple[str, Tuple[int, int, int, int]]:
        side = min(width, height)
        left, top = (width - side) // 2, (height - side) // 2
        return "center", (left, top, left + side, top + side)

    if leaf.sum() / area < MIN_LEAF_FRACTION:
        return center_box()

    yy, xx = np.mgrid[0:sh, 0:sw]
    yn, xn = yy / float(sh), xx / float(sw)
    in_corner = (
        ((xn < 0.22) & (yn < 0.25))
        | ((xn > 0.72) & (yn < 0.32))
        | ((xn > 0.58) & (yn > 0.84))
    )

    v_mean = ndi.uniform_filter(V, size=7)
    v_sq_mean = ndi.uniform_filter(V * V, size=7)
    v_std = np.sqrt(np.maximum(0.0, v_sq_mean - v_mean * v_mean))
    contrast_ok = v_std >= max(8.0, float(np.percentile(v_std, 45)))

    leaf_closed = ndi.binary_closing(leaf, structure=np.ones((3, 3), bool), iterations=4)
    green_near = ndi.uniform_filter(leaf.astype(np.float32), size=max(9, int(0.09 * max(sw, sh))))

    brown_yellow = (H >= 5) & (H <= 44) & (S >= 58) & (V >= 50) & (V <= 238)
    pale_center = (S <= 60) & (V >= 145) & (V <= 245) & leaf_closed

    lesion_mask = (
        ((brown_yellow & (green_near >= 0.30) & contrast_ok) | (pale_center & (green_near >= 0.35)))
        & (~leaf)
        & (~in_corner)
    )
    lesion_mask = ndi.binary_opening(lesion_mask, iterations=1)

    sx, sy = width / float(sw), height / float(sh)

    if lesion_mask.sum() / area >= MIN_LESION_FRACTION:
        salience = (
            lesion_mask.astype(np.float32)
            * (1.0 + 0.8 * pale_center.astype(np.float32))
            * (0.5 + v_std / (float(v_std.max()) + 1e-5))
        )
        win = max(15, int(0.35 * min(sw, sh)))
        density = ndi.uniform_filter(salience, size=win)
        py, px = np.unravel_index(np.argmax(density), density.shape)

        rad = int(0.30 * min(sw, sh))
        local_mask = (np.abs(yy - py) <= rad) & (np.abs(xx - px) <= rad) & lesion_mask
        bbox = _bbox(local_mask)
        if bbox is not None:
            x0, y0, x1, y1 = bbox
            ox0, oy0, ox1, oy1 = x0 * sx, y0 * sy, x1 * sx, y1 * sy
            bw, bh = ox1 - ox0, oy1 - oy0
            pad_x = max(14.0, bw * 0.20)
            pad_y = max(14.0, bh * 0.20)
            tw = min(float(width), max(float(MIN_CROP_PIXELS), bw + 2.0 * pad_x))
            th = min(float(height), max(float(MIN_CROP_PIXELS), bh + 2.0 * pad_y))
            if tw > th * 1.5:
                th = min(float(height), tw / 1.5)
            elif th > tw * 1.5:
                tw = min(float(width), th / 1.5)
            cx, cy = (ox0 + ox1) / 2.0, (oy0 + oy1) / 2.0
            left = round(min(max(0.0, cx - tw / 2.0), width - tw))
            top = round(min(max(0.0, cy - th / 2.0), height - th))
            right = min(width, left + round(tw))
            bottom = min(height, top + round(th))
            return "lesion", (left, top, right, bottom)

    bbox = _bbox(_largest_components(leaf, keep_ratio=0.3))
    if bbox is not None:
        x0, y0, x1, y1 = bbox
        left = max(0, round(x0 * sx))
        top = max(0, round(y0 * sy))
        right = min(width, round(x1 * sx))
        bottom = min(height, round(y1 * sy))
        return "leaf", (left, top, right, bottom)

    return center_box()


def crop_lesion_region(image: Image.Image, size: int = 224) -> CropResult:
    """Ưu tiên dùng YOLO11s-seg (`best.pt`) để phân vùng lá/vết bệnh; dự phòng sang HSV nếu không phát hiện."""
    rgb = image.convert("RGB")
    yolo_res = _try_yolo_crop(rgb, size=size)
    if yolo_res is not None:
        return yolo_res

    method, box = locate_region(rgb)
    raw_crop = rgb.crop(box)
    resized = raw_crop.resize((size, size), Image.Resampling.BICUBIC)
    return CropResult(image=resized, raw_crop=raw_crop, method=method, box=box, yolo_probs=None)
