# -*- coding: utf-8 -*-
"""RiceSense — COCO -> vùng cây -> triệu chứng -> Multimodal

Phiên bản chuẩn hóa cho dự án RiceSense (chạy trực tiếp trên cả máy cục bộ Windows/Linux và Google Colab):
- Tự động nhận diện đường dẫn dự án cục bộ (`rice-disease.v2-rice-disease-seg.coco`) hoặc Google Colab Drive.
- Thay thế phụ thuộc cứng `google.colab`, `IPython.display`, `cv2`, `pycocotools` bằng bộ xử lý thuần
  `PIL` + `numpy` + `scipy` (hỗ trợ đầy đủ Polygon, COCO LEB128 RLE, BBox, Contour cho YOLO-Seg và đường dẫn tiếng Việt).
- Chuẩn hóa tên 9 lớp bệnh khớp tuyệt đối với `src/image.py`, `src/text.py`, `src/late_fusion.py` và `backend/`.
- Chuẩn hóa tên tập `valid` -> `val`, tách bạch `group_id` (duy nhất mỗi crop) và `source_group_id` (gom theo ảnh gốc).
"""

# ==============================================================================
# 1. KHAI BÁO CÁC THƯ VIỆN (IMPORTS)
# ==============================================================================
import argparse
import hashlib
import importlib
import importlib.util
import inspect
import json
import os
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

os.environ.setdefault('USE_TF', '0')
os.environ.setdefault('TRANSFORMERS_NO_TF', '1')

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image, ImageDraw
from scipy import ndimage
from torchvision.ops import nms
from tqdm import tqdm

# ==============================================================================
# 2. CẤU HÌNH VÀ HẰNG SỐ CHUẨN DỰ ÁN (PROJECT CONFIG & CONSTANTS)
# ==============================================================================
EXPECTED_CLASSES = [
    'Bacterial Leaf Blight',
    'Bakanae Disease',
    'Blast',
    'Brown Spot',
    'False Smut',
    'Healthy',
    'Leaf Scald',
    'Narrow Brown Spot',
    'Sheath Blight',
]

COCO_CATEGORY_MAP = {
    'bacterialleaf blight': 'Bacterial Leaf Blight',
    'bacterial leaf blight': 'Bacterial Leaf Blight',
    'bakanae': 'Bakanae Disease',
    'bakanae disease': 'Bakanae Disease',
    'blast': 'Blast',
    'brown spot': 'Brown Spot',
    'false smut': 'False Smut',
    'healthy': 'Healthy',
    'leafscald': 'Leaf Scald',
    'leaf scald': 'Leaf Scald',
    'narrowbrown spot': 'Narrow Brown Spot',
    'narrow brown spot': 'Narrow Brown Spot',
    'sheathblight': 'Sheath Blight',
    'sheath blight': 'Sheath Blight',
}

ONTOLOGY = {
    'brown round spot': 'dom_nau_tron',
    'narrow elongated brown lesion': 'vet_nau_hep',
    'spindle shaped lesion with gray center': 'vet_hinh_thoi',
    'yellow discolored leaf tissue': 'vung_vang',
    'dry brown leaf tip or margin': 'vung_kho_chay',
    'gray oval lesion with brown border': 'vet_xam_bau_duc',
    'round swollen yellow or green mass on rice grain': 'khoi_bat_thuong_tren_hat',
    'dark discolored panicle neck': 'vet_sam_co_bong',
    'brown and pale concentric bands on leaf': 'vet_dai_mau_xen_ke',
}

VI = dict(
    zip(
        ONTOLOGY.values(),
        [
            'đốm nâu tròn',
            'vết nâu dài hẹp',
            'vết hình thoi có tâm xám',
            'vùng vàng màu',
            'vùng khô cháy màu nâu',
            'vết xám hình bầu dục có viền nâu',
            'khối phồng màu vàng hoặc xanh trên hạt',
            'vùng sẫm màu ở cổ bông',
            'vết có các dải màu nâu và nhạt xen kẽ',
        ],
    )
)

SYMPTOM_CLASSES = list(ONTOLOGY.values())
BOX_THRESHOLD = 0.30
TEXT_THRESHOLD = 0.25
MIN_AREA = 12
MIN_INSIDE = 0.60
DINO_MODEL_ID = 'IDEA-Research/grounding-dino-tiny'
SAM_MODEL_ID = 'facebook/sam-vit-base'
PREFIX = (
    'Quan sát hình ảnh cây lúa và mô tả các triệu chứng thực sự nhìn thấy bằng tiếng Việt. '
    'Không suy diễn hoặc nêu tên bệnh.'
)


# ==============================================================================
# 3. HÀM TIỆN ÍCH HỆ THỐNG, COCO RLE, MASK & HÌNH ẢNH (PURE PYTHON/NUMPY/PIL)
# ==============================================================================
def maybe_mount_colab_drive() -> bool:
    """Chỉ mount Google Drive khi thực sự đang chạy trên môi trường Google Colab."""
    in_colab = importlib.util.find_spec('google.colab') is not None and Path('/content').exists()
    if in_colab and not Path('/content/drive/MyDrive').exists():
        colab_drive = importlib.import_module('google.colab.drive')
        colab_drive.mount('/content/drive')
    return in_colab


def resolve_paths(coco_root_arg: str | None, out_dir_arg: str | None) -> tuple[Path, Path]:
    """Xác định thư mục dữ liệu COCO và thư mục xuất kết quả cho cả Local và Colab."""
    in_colab = maybe_mount_colab_drive()
    local_root = Path(__file__).resolve().parent.parent if '__file__' in globals() else Path.cwd()

    local_hf_cache = local_root / 'artifacts' / 'hf_cache'
    if local_hf_cache.is_dir() and 'HF_HOME' not in os.environ:
        os.environ['HF_HOME'] = str(local_hf_cache)

    env_coco = os.environ.get('RICESENSE_COCO_ROOT', '').strip()
    env_out = os.environ.get('RICESENSE_SYMPTOM_OUT', '').strip()

    if coco_root_arg:
        coco_root = Path(coco_root_arg)
    elif env_coco:
        coco_root = Path(env_coco)
    elif (local_root / 'rice-disease.v2-rice-disease-seg.coco').is_dir():
        coco_root = local_root / 'rice-disease.v2-rice-disease-seg.coco'
    else:
        coco_root = Path('/content/drive/MyDrive/rice_multimodal_project/rice-disease.v2-rice-disease-seg.coco')

    if out_dir_arg:
        out_dir = Path(out_dir_arg)
    elif env_out:
        out_dir = Path(env_out)
    elif in_colab and Path('/content/drive/MyDrive').exists():
        out_dir = Path('/content/drive/MyDrive/rice_multimodal_project/symptom_pipeline_v1')
    else:
        out_dir = local_root / 'artifacts' / 'symptom_pipeline_v1'

    return coco_root, out_dir


def normalize_split(split_name: str) -> str:
    """Chuẩn hóa tên split về chuẩn dự án ('train', 'val', 'test')."""
    s = str(split_name).strip().lower()
    if s in ('valid', 'validation'):
        return 'val'
    return s


def normalize_category(raw_name: str) -> str:
    """Chuẩn hóa tên lớp bệnh từ COCO sang đúng 9 lớp chuẩn của dự án RiceSense."""
    cleaned = ' '.join(str(raw_name).strip().lower().split())
    if cleaned in COCO_CATEGORY_MAP:
        return COCO_CATEGORY_MAP[cleaned]
    for expected in EXPECTED_CLASSES:
        if expected.lower() == cleaned:
            return expected
    raise ValueError(
        f"Nhãn COCO '{raw_name}' không khớp danh sách 9 bệnh chuẩn của dự án: {EXPECTED_CLASSES}"
    )


def dump_json(path: Path, obj: Any) -> None:
    """Lưu dữ liệu JSON chuẩn UTF-8."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def load_rgb_image(path: Path) -> np.ndarray:
    """Đọc ảnh RGB an toàn với đường dẫn Unicode trên Windows/Linux."""
    with Image.open(path) as raw:
        raw.load()
        return np.asarray(raw.convert('RGB'), dtype=np.uint8)


def load_mask_image(path: Path) -> np.ndarray:
    """Đọc ảnh mask nhị phân (bool)."""
    with Image.open(path) as raw:
        raw.load()
        return np.asarray(raw.convert('L'), dtype=np.uint8) > 0


def save_image(path: Path, arr: np.ndarray) -> None:
    """Lưu mảng ảnh RGB hoặc Grayscale ra đĩa an toàn với Unicode."""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.asarray(arr, dtype=np.uint8)
    mode = 'L' if data.ndim == 2 else 'RGB'
    Image.fromarray(data, mode=mode).save(path)


def encode_rle(mask: np.ndarray) -> dict[str, Any]:
    """Mã hóa mặt nạ nhị phân sang chuẩn COCO Compressed RLE (LEB128) tương thích pycocotools."""
    h, w = int(mask.shape[0]), int(mask.shape[1])
    flat = np.asarray(mask > 0, dtype=np.uint8).ravel(order='F')
    if flat.size == 0:
        cnts = [0]
    else:
        diffs = np.flatnonzero(flat[1:] != flat[:-1]) + 1
        bounds = np.concatenate(([0], diffs, [flat.size]))
        runs = np.diff(bounds).astype(int).tolist()
        cnts = ([0] + runs) if int(flat[0]) == 1 else runs

    out_chars: list[str] = []
    for i, val in enumerate(cnts):
        x = int(val)
        if i > 2:
            x -= int(cnts[i - 2])
        more = True
        while more:
            c = x & 0x1F
            x >>= 5
            if c & 0x10:
                more = x != -1
            else:
                more = x != 0
            if more:
                c |= 0x20
            out_chars.append(chr(c + 48))
    return {'size': [h, w], 'counts': ''.join(out_chars)}


def decode_rle(rle: dict[str, Any]) -> np.ndarray:
    """Giải mã COCO RLE (cả chuỗi nén LEB128 và danh sách số nguyên) thành mặt nạ (H, W) uint8."""
    h, w = int(rle['size'][0]), int(rle['size'][1])
    counts_raw = rle['counts']
    if isinstance(counts_raw, bytes):
        counts_raw = counts_raw.decode('ascii')

    if isinstance(counts_raw, str):
        cnts: list[int] = []
        p = 0
        n = len(counts_raw)
        while p < n:
            x = 0
            k = 0
            more = 1
            while more:
                c = ord(counts_raw[p]) - 48
                x |= (c & 0x1F) << (5 * k)
                more = c & 0x20
                p += 1
                k += 1
                if not more and (c & 0x10):
                    x |= -1 << (5 * k)
            if len(cnts) > 2:
                x += cnts[-2]
            cnts.append(x)
    else:
        cnts = [int(v) for v in counts_raw]

    if not cnts:
        return np.zeros((h, w), dtype=np.uint8)
    vals = np.arange(len(cnts), dtype=np.uint8) % 2
    flat = np.repeat(vals, cnts)
    if flat.size != h * w:
        raise ValueError(f'Kích thước RLE không khớp: {flat.size} != {h * w}')
    return flat.reshape((h, w), order='F')


def mask_to_bbox(mask: np.ndarray) -> list[float]:
    """Tính khung bao chuẩn COCO [x, y, width, height] từ mặt nạ nhị phân."""
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        return [0.0, 0.0, 0.0, 0.0]
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    return [float(x0), float(y0), float(x1 - x0 + 1), float(y1 - y0 + 1)]


def ann_to_mask(ann: dict[str, Any], height: int, width: int) -> np.ndarray:
    """Chuyển annotation COCO (Polygon hoặc RLE) sang mặt nạ nhị phân uint8 (0/1)."""
    seg = ann.get('segmentation')
    if isinstance(seg, list):
        canvas = Image.new('L', (width, height), 0)
        drawer = ImageDraw.Draw(canvas)
        for poly in seg:
            if isinstance(poly, list) and len(poly) >= 6:
                pts = [(float(poly[i]), float(poly[i + 1])) for i in range(0, len(poly) - 1, 2)]
                if len(pts) >= 3:
                    drawer.polygon(pts, outline=1, fill=1)
        return np.asarray(canvas, dtype=np.uint8)
    if isinstance(seg, dict) and 'counts' in seg:
        rle_obj = dict(seg)
        if 'size' not in rle_obj:
            rle_obj['size'] = [height, width]
        return decode_rle(rle_obj)
    return np.zeros((height, width), dtype=np.uint8)


def largest_contour_polygon(mask: np.ndarray) -> np.ndarray:
    """Trích xuất đường bao ngoài lớn nhất của mặt nạ thành đa giác (N, 2) cho YOLO Segmentation."""
    binary = np.asarray(mask > 0, dtype=np.uint8)
    if int(binary.sum()) == 0:
        return np.empty((0, 2), dtype=np.float64)

    labeled, num_features = ndimage.label(binary)
    if num_features == 0:
        return np.empty((0, 2), dtype=np.float64)

    areas = np.bincount(labeled.ravel())
    areas[0] = 0
    comp = labeled == int(areas.argmax())
    padded = np.pad(comp, 1, mode='constant', constant_values=False)

    ys, xs = np.where(comp)
    edges: dict[tuple[int, int], list[tuple[int, int]]] = defaultdict(list)
    for y, x in zip(ys.tolist(), xs.tolist()):
        py, px = y + 1, x + 1
        if not padded[py - 1, px]:
            edges[(x, y)].append((x + 1, y))
        if not padded[py, px + 1]:
            edges[(x + 1, y)].append((x + 1, y + 1))
        if not padded[py + 1, px]:
            edges[(x + 1, y + 1)].append((x, y + 1))
        if not padded[py, px - 1]:
            edges[(x, y + 1)].append((x, y))

    if not edges:
        return np.empty((0, 2), dtype=np.float64)

    start = min(edges.keys(), key=lambda pt: (pt[1], pt[0]))
    right_turn = {(1, 0): (0, 1), (0, 1): (-1, 0), (-1, 0): (0, -1), (0, -1): (1, 0)}

    poly: list[tuple[int, int]] = [start]
    curr = start
    prev_dir = (1, 0)
    max_steps = sum(len(v) for v in edges.values()) + 4

    for _ in range(max_steps):
        candidates = edges.get(curr, [])
        if not candidates:
            break
        if len(candidates) == 1:
            nxt = candidates.pop()
        else:
            preferred = right_turn.get(prev_dir, (0, 0))
            chosen_idx = 0
            for idx, cand in enumerate(candidates):
                if (cand[0] - curr[0], cand[1] - curr[1]) == preferred:
                    chosen_idx = idx
                    break
            nxt = candidates.pop(chosen_idx)

        step_dir = (nxt[0] - curr[0], nxt[1] - curr[1])
        if len(poly) >= 2 and step_dir == prev_dir:
            poly[-1] = nxt
        else:
            poly.append(nxt)
        prev_dir = step_dir
        curr = nxt
        if curr == start:
            break

    if len(poly) > 1 and poly[-1] == poly[0]:
        poly.pop()
    if len(poly) < 3:
        return np.empty((0, 2), dtype=np.float64)
    return np.asarray(poly, dtype=np.float64)


def render_overlay(raw_rgb: np.ndarray, detections: list[dict[str, Any]]) -> np.ndarray:
    """Vẽ mặt nạ bán trong suốt và khung bao triệu chứng lên ảnh crop RGB."""
    base = raw_rgb.astype(np.float32)
    canvas = base.copy()
    for det in detections:
        mask = decode_rle(det['segmentation']) > 0
        canvas[mask] = np.array([255.0, 180.0, 0.0], dtype=np.float32)

    blended = np.clip(base * 0.65 + canvas * 0.35, 0, 255).astype(np.uint8)
    pil_im = Image.fromarray(blended, mode='RGB')
    drawer = ImageDraw.Draw(pil_im)

    for det in detections:
        x, y, bw, bh = [int(round(v)) for v in det['bbox']]
        drawer.rectangle([x, y, x + max(1, bw), y + max(1, bh)], outline=(0, 255, 0), width=1)
        drawer.text((x + 2, max(2, y - 10)), str(det['label']), fill=(0, 255, 0))

    return np.asarray(pil_im, dtype=np.uint8)


# ==============================================================================
# 4. BƯỚC 1 — TÁCH ROI THEO COCO & CHUẨN HÓA MANIFEST DỰ ÁN
# ==============================================================================
def prepare_split_crops(split: str, folder: Path, out_dir: Path, limit: int | None = None) -> list[dict[str, Any]]:
    """Đọc _annotations.coco.json, cắt gọn ROI, xóa nền nhiễu và chuẩn hóa nhãn 9 bệnh."""
    json_path = folder / '_annotations.coco.json'
    coco_data = json.loads(json_path.read_text(encoding='utf-8'))

    imgs_by_id = {int(img['id']): img for img in coco_data.get('images', [])}
    cats_by_id = {int(cat['id']): str(cat['name']) for cat in coco_data.get('categories', [])}
    anns = sorted(coco_data.get('annotations', []), key=lambda a: int(a['id']))
    if limit is not None:
        anns = anns[:limit]

    mapping_path = out_dir / 'crops' / split / 'crop_mapping.json'
    if mapping_path.is_file():
        cached = json.loads(mapping_path.read_text(encoding='utf-8'))
        if len(cached) >= len(anns) and (not anns or Path(cached[0]['raw']).is_file()):
            return cached[: len(anns)]

    norm_split = normalize_split(split)
    rows: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []

    for ann in tqdm(anns, desc=f'Bước 1 - Tách ROI [{split}]'):
        aid = int(ann['id'])
        try:
            info = imgs_by_id.get(int(ann['image_id']))
            if info is None:
                raise ValueError('missing image_id in images table')

            img_path = folder / str(info['file_name'])
            if not img_path.is_file():
                raise ValueError(f'missing image: {img_path.name}')

            img = load_rgb_image(img_path)
            h_img, w_img = int(img.shape[0]), int(img.shape[1])
            if (h_img, w_img) != (int(info['height']), int(info['width'])):
                raise ValueError(f"size mismatch: {(h_img, w_img)} != {(info['height'], info['width'])}")

            mask = ann_to_mask(ann, h_img, w_img)
            ys, xs = np.where(mask > 0)
            if len(xs) == 0:
                raise ValueError('empty mask')

            x, y = int(xs.min()), int(ys.min())
            x2, y2 = int(xs.max()) + 1, int(ys.max()) + 1
            crop = img[y:y2, x:x2]
            roi = mask[y:y2, x:x2]
            masked_crop = crop * roi[:, :, None]

            raw_cat = cats_by_id.get(int(ann['category_id']), '')
            canonical_label = normalize_category(raw_cat)

            key = f"{split}_{info['id']}_{aid}"
            paths = {k: out_dir / 'crops' / split / k / f'{key}.png' for k in ('raw', 'masked', 'mask')}
            save_image(paths['raw'], crop)
            save_image(paths['masked'], masked_crop)
            save_image(paths['mask'], roi * 255)

            rows.append(
                {
                    'key': key,
                    'group_id': key,
                    'source_group_id': f"{norm_split}:{info['id']}",
                    'split': split,
                    'project_split': norm_split,
                    'original_file': str(info['file_name']),
                    'original_image_id': int(info['id']),
                    'parent_annotation_id': aid,
                    'raw_category': raw_cat,
                    'parent_category': canonical_label,
                    'offset_x': x,
                    'offset_y': y,
                    'width': x2 - x,
                    'height': y2 - y,
                    'original_width': w_img,
                    'original_height': h_img,
                    'raw': str(paths['raw']),
                    'masked': str(paths['masked']),
                    'mask': str(paths['mask']),
                }
            )
        except Exception as exc:
            errors.append({'annotation_id': aid, 'error': str(exc)})

    dump_json(mapping_path, rows)
    dump_json(out_dir / 'crops' / split / 'errors.json', errors)
    return rows


# ==============================================================================
# 5. BƯỚC 2 — PHÁT HIỆN TRIỆU CHỨNG BẰNG GROUNDING DINO + SAM
# ==============================================================================
def map_detected_phrase(raw_label: str) -> str | None:
    """Ánh xạ nhãn văn bản từ Grounding DINO về mã triệu chứng trong ONTOLOGY."""
    cleaned = ' '.join(str(raw_label).strip().lower().strip('.').split())
    if not cleaned:
        return None
    if cleaned in ONTOLOGY:
        return ONTOLOGY[cleaned]
    for phrase, cl in ONTOLOGY.items():
        if cleaned == phrase or phrase in cleaned or cleaned in phrase:
            return cl
    tokens = set(cleaned.split())
    best_cl: str | None = None
    best_score = 0.0
    for phrase, cl in ONTOLOGY.items():
        p_tokens = set(phrase.split())
        overlap = len(tokens & p_tokens) / max(1, len(tokens | p_tokens))
        if overlap > best_score:
            best_score = overlap
            best_cl = cl
    return best_cl if best_score >= 0.4 else None


def load_grounding_sam(device: str, local_files_only: bool = False) -> dict[str, Any] | None:
    """Nạp động Grounding DINO + SAM từ transformers (nếu đã cài đặt)."""
    if importlib.util.find_spec('transformers') is None:
        return None
    if local_files_only:
        os.environ['HF_HUB_OFFLINE'] = '1'
    tf_mod = importlib.import_module('transformers')
    auto_proc = getattr(tf_mod, 'AutoProcessor')
    auto_det = getattr(tf_mod, 'AutoModelForZeroShotObjectDetection')
    sam_proc_cls = getattr(tf_mod, 'SamProcessor')
    sam_model_cls = getattr(tf_mod, 'SamModel')

    dp = auto_proc.from_pretrained(DINO_MODEL_ID, local_files_only=local_files_only)
    dm = auto_det.from_pretrained(DINO_MODEL_ID, local_files_only=local_files_only).to(device).eval()
    sp = sam_proc_cls.from_pretrained(SAM_MODEL_ID, local_files_only=local_files_only)
    sm = sam_model_cls.from_pretrained(SAM_MODEL_ID, local_files_only=local_files_only).to(device).eval()

    post_params = inspect.signature(dp.post_process_grounded_object_detection).parameters
    return {'dp': dp, 'dm': dm, 'sp': sp, 'sm': sm, 'post_params': set(post_params.keys())}


@torch.inference_mode()
# DINO/SAM chỉ đề xuất vùng triệu chứng; cần review và đối chiếu chuyên môn trước khi xem là nhãn xác nhận.
def predict_symptoms_for_crop(
    row: dict[str, Any],
    bundle: dict[str, Any],
    device: str,
    separate_prompts: bool = False,
) -> list[dict[str, Any]]:
    """Chạy Grounding DINO + SAM đề xuất vùng triệu chứng chi tiết bên trong ROI."""
    dp = bundle['dp']
    dm = bundle['dm']
    sp = bundle['sp']
    sm = bundle['sm']
    post_params: set[str] = bundle['post_params']

    with Image.open(row['raw']) as raw_im:
        raw_im.load()
        im = raw_im.convert('RGB')
    w, h = im.size
    if w < 5 or h < 5:
        return []

    roi = load_mask_image(Path(row['mask']))
    candidates: list[tuple[list[float], float, str]] = []

    post_kwargs: dict[str, Any] = {'target_sizes': [(h, w)]}
    if 'box_threshold' in post_params:
        post_kwargs['box_threshold'] = BOX_THRESHOLD
    elif 'threshold' in post_params:
        post_kwargs['threshold'] = BOX_THRESHOLD
    if 'text_threshold' in post_params:
        post_kwargs['text_threshold'] = TEXT_THRESHOLD

    if separate_prompts:
        for phrase, cl in ONTOLOGY.items():
            inputs = dp(images=im, text=phrase + '.', return_tensors='pt').to(device)
            out = dm(**inputs)
            det_res = dp.post_process_grounded_object_detection(out, inputs.input_ids, **post_kwargs)[0]
            for box, score in zip(det_res['boxes'].cpu(), det_res['scores'].cpu()):
                b = box.numpy().astype(np.float64)
                b[[0, 2]] = np.clip(b[[0, 2]], 0, w)
                b[[1, 3]] = np.clip(b[[1, 3]], 0, h)
                if b[2] > b[0] and b[3] > b[1]:
                    candidates.append((b.tolist(), float(score), cl))
    else:
        combined_text = '. '.join(ONTOLOGY.keys()) + '.'
        inputs = dp(images=im, text=combined_text, return_tensors='pt').to(device)
        out = dm(**inputs)
        det_res = dp.post_process_grounded_object_detection(out, inputs.input_ids, **post_kwargs)[0]
        raw_labels = det_res.get('text_labels', det_res.get('labels', []))
        for box, score, raw_lbl in zip(det_res['boxes'].cpu(), det_res['scores'].cpu(), raw_labels):
            cl_mapped = map_detected_phrase(str(raw_lbl))
            if cl_mapped is None:
                continue
            b = box.numpy().astype(np.float64)
            b[[0, 2]] = np.clip(b[[0, 2]], 0, w)
            b[[1, 3]] = np.clip(b[[1, 3]], 0, h)
            if b[2] > b[0] and b[3] > b[1]:
                candidates.append((b.tolist(), float(score), cl_mapped))

    if not candidates:
        return []

    boxes_tensor = torch.tensor([c[0] for c in candidates], dtype=torch.float32)
    scores_tensor = torch.tensor([c[1] for c in candidates], dtype=torch.float32)
    keep = nms(boxes_tensor, scores_tensor, 0.5).tolist()[:40]
    kept_candidates = [candidates[idx] for idx in keep]
    keep_boxes = [c[0] for c in kept_candidates]

    results: list[dict[str, Any]] = []
    try:
        # Chạy SAM vision_encoder đúng 1 lần duy nhất cho toàn bộ danh sách box của ảnh
        inp = sp(im, input_boxes=[keep_boxes], return_tensors='pt').to(device)
        out = sm(**inp, multimask_output=False)
        masks_batch = sp.image_processor.post_process_masks(
            out.pred_masks.cpu(),
            inp['original_sizes'].cpu(),
            inp['reshaped_input_sizes'].cpu(),
        )[0].numpy()

        for box_idx, (_, score, cl) in enumerate(kept_candidates):
            mask = masks_batch[box_idx].reshape(-1, h, w)[0] > 0
            area = int(mask.sum())
            inside = mask & roi
            inside_area = int(inside.sum())
            if area == 0 or inside_area / area < MIN_INSIDE or inside_area < MIN_AREA:
                continue
            rle = encode_rle(inside)
            bbox = mask_to_bbox(inside)
            results.append(
                {
                    'label': cl,
                    'score': score,
                    'bbox': bbox,
                    'segmentation': rle,
                    'area': inside_area,
                }
            )
    except Exception:
        for b, score, cl in kept_candidates:
            try:
                inp = sp(im, input_boxes=[[b]], return_tensors='pt').to(device)
                out = sm(**inp, multimask_output=False)
                masks = sp.image_processor.post_process_masks(
                    out.pred_masks.cpu(),
                    inp['original_sizes'].cpu(),
                    inp['reshaped_input_sizes'].cpu(),
                )
                mask = masks[0].numpy().reshape(-1, h, w)[0] > 0
                area = int(mask.sum())
                inside = mask & roi
                inside_area = int(inside.sum())
                if area == 0 or inside_area / area < MIN_INSIDE or inside_area < MIN_AREA:
                    continue
                rle = encode_rle(inside)
                bbox = mask_to_bbox(inside)
                results.append(
                    {
                        'label': cl,
                        'score': score,
                        'bbox': bbox,
                        'segmentation': rle,
                        'area': inside_area,
                    }
                )
            except Exception:
                continue

    return results


# ==============================================================================
# 6. CÁC BƯỚC HẬU XỬ LÝ: OVERLAY, XUẤT COCO/YOLO, MULTIMODAL & KIỂM TRA RÒ RỈ
# ==============================================================================
def build_overlays_and_review(run_dir: Path, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Bước 3: Sinh ảnh đối chiếu overlay và cập nhật bảng review.csv."""
    review_path = run_dir / 'review.csv'
    old: dict[str, dict[str, Any]] = {}
    if review_path.exists():
        old_df = pd.read_csv(review_path, dtype=str, keep_default_na=False)
        if 'key' in old_df.columns:
            old = {str(k): v for k, v in old_df.set_index('key').to_dict('index').items()}

    review: list[dict[str, Any]] = []
    for rec in tqdm(records, desc='Bước 3 - Tạo Overlay & Review'):
        r = rec['row']
        raw_img = load_rgb_image(Path(r['raw']))
        overlay_img = render_overlay(raw_img, rec['detections'])
        overlay_path = run_dir / 'overlays' / f"{r['key']}.png"
        save_image(overlay_path, overlay_img)

        count = len(rec['detections'])
        auto_status = 'approved' if count > 0 else 'approved_no_visible'
        prev = old.get(str(r['key']), {})
        prev_status = str(prev.get('status', '')).strip()

        review.append(
            {
                'key': r['key'],
                'split': r['split'],
                'project_split': normalize_split(r['split']),
                'label': r['parent_category'],
                'raw': r['raw'],
                'overlay': str(overlay_path),
                'count': count,
                'status': prev_status if prev_status else auto_status,
                'corrected_text': str(prev.get('corrected_text', '')).strip(),
            }
        )

    pd.DataFrame(review).to_csv(review_path, index=False, encoding='utf-8-sig')
    print(f'Đã lưu bảng duyệt tại: {review_path}')
    return review


def export_proposed_coco_and_yolo(
    run_dir: Path,
    splits: dict[str, Path],
    records: list[dict[str, Any]],
) -> None:
    """Bước 4: Xuất bộ nhãn triệu chứng đề xuất sang COCO (crop & ảnh gốc) và YOLO Det/Seg."""
    export_dir = run_dir / 'proposed_dataset'
    for split in splits:
        images: list[dict[str, Any]] = []
        anns: list[dict[str, Any]] = []
        original_images: dict[int, dict[str, Any]] = {}
        original_anns: list[dict[str, Any]] = []

        split_records = [z for z in records if z['row']['split'] == split]
        for rec in split_records:
            r = rec['row']
            iid = len(images) + 1
            w, h = int(r['width']), int(r['height'])
            name = f"{r['key']}.png"

            dest = export_dir / 'images' / split / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(r['raw'], dest)
            images.append({'id': iid, 'file_name': name, 'width': w, 'height': h})

            oid = int(r['original_image_id'])
            original_images[oid] = {
                'id': oid,
                'file_name': r['original_file'],
                'width': int(r['original_width']),
                'height': int(r['original_height']),
            }

            det_lines: list[str] = []
            seg_lines: list[str] = []
            for d in rec['detections']:
                cl = SYMPTOM_CLASSES.index(str(d['label']))
                x, y, bw, bh = [float(v) for v in d['bbox']]
                mask = decode_rle(d['segmentation'])

                anns.append(
                    {
                        'id': len(anns) + 1,
                        'image_id': iid,
                        'category_id': cl + 1,
                        'bbox': d['bbox'],
                        'area': int(d['area']),
                        'segmentation': d['segmentation'],
                        'iscrowd': 0,
                        'score': float(d['score']),
                    }
                )

                orig_h, orig_w = int(r['original_height']), int(r['original_width'])
                ox, oy = int(r['offset_x']), int(r['offset_y'])
                full = np.zeros((orig_h, orig_w), dtype=np.uint8)
                full[oy : oy + h, ox : ox + w] = mask

                orig_rle = encode_rle(full)
                original_anns.append(
                    {
                        'id': len(original_anns) + 1,
                        'image_id': oid,
                        'category_id': cl + 1,
                        'bbox': mask_to_bbox(full),
                        'area': int(full.sum()),
                        'segmentation': orig_rle,
                        'iscrowd': 0,
                        'score': float(d['score']),
                    }
                )

                xc_norm = np.clip((x + bw / 2.0) / w, 0.0, 1.0)
                yc_norm = np.clip((y + bh / 2.0) / h, 0.0, 1.0)
                bw_norm = np.clip(bw / w, 0.0, 1.0)
                bh_norm = np.clip(bh / h, 0.0, 1.0)
                det_lines.append(f'{cl} {xc_norm:.6f} {yc_norm:.6f} {bw_norm:.6f} {bh_norm:.6f}')

                pts = largest_contour_polygon(mask)
                if len(pts) >= 3:
                    norm_pts = np.clip(pts / np.array([w, h], dtype=np.float64), 0.0, 1.0).ravel()
                    coords_str = ' '.join(f'{v:.6f}' for v in norm_pts)
                    seg_lines.append(f'{cl} {coords_str}')

            for typ, lines in (('detection', det_lines), ('segmentation', seg_lines)):
                lbl_path = export_dir / typ / 'labels' / split / f"{r['key']}.txt"
                lbl_path.parent.mkdir(parents=True, exist_ok=True)
                lbl_path.write_text('\n'.join(lines), encoding='utf-8')

        cats = [{'id': i + 1, 'name': c} for i, c in enumerate(SYMPTOM_CLASSES)]
        dump_json(
            export_dir / 'coco' / split / '_annotations.coco.json',
            {'images': images, 'annotations': anns, 'categories': cats},
        )
        dump_json(
            export_dir / 'original_coco' / split / '_annotations.coco.json',
            {'images': list(original_images.values()), 'annotations': original_anns, 'categories': cats},
        )

    val_folder = 'valid' if 'valid' in splits else 'val'
    for typ in ('detection', 'segmentation'):
        task_root = export_dir / typ
        task_root.mkdir(parents=True, exist_ok=True)
        for split in splits:
            src = export_dir / 'images' / split
            if src.exists():
                shutil.copytree(src, task_root / 'images' / split, dirs_exist_ok=True)
        with (task_root / 'data.yaml').open('w', encoding='utf-8') as f_yaml:
            yaml.safe_dump(
                {
                    'path': str(task_root),
                    'train': 'images/train',
                    'val': f'images/{val_folder}',
                    'test': 'images/test',
                    'names': SYMPTOM_CLASSES,
                },
                stream=f_yaml,
                allow_unicode=True,
                sort_keys=False,
            )


# Chỉ bản ghi có trạng thái được duyệt trong review.csv mới được xuất vào dữ liệu multimodal.
def export_approved_multimodal(run_dir: Path, records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Bước 5: Xuất dữ liệu Multimodal chuẩn hóa tên lớp, split ('train'/'val'/'test') và group_id."""
    review_path = run_dir / 'review.csv'
    reviews_df = pd.read_csv(review_path, dtype=str, keep_default_na=False)
    reviews = {str(k): v for k, v in reviews_df.set_index('key').to_dict('index').items()}

    output: list[dict[str, Any]] = []
    for rec in records:
        r = rec['row']
        rv = reviews.get(str(r['key']), {})
        status = str(rv.get('status', 'pending')).strip()
        ds = rec['detections']

        if status == 'approved_no_visible' and not ds:
            text = 'Không quan sát thấy triệu chứng bệnh rõ ràng trên các bộ phận cây lúa xuất hiện trong hình ảnh.'
        elif status == 'approved' and ds:
            counts = Counter(str(d['label']) for d in ds)
            text = 'Quan sát thấy ' + ', '.join(f'{num} {VI[cl]}' for cl, num in counts.items()) + '.'
        else:
            continue

        corrected = str(rv.get('corrected_text', '')).strip()
        if corrected:
            text = corrected

        norm_split = normalize_split(r['split'])
        output.append(
            {
                'image_path': r['raw'],
                'masked_image_path': r['masked'],
                'text': text,
                'label': r['parent_category'],
                'raw_category': r.get('raw_category', r['parent_category']),
                'split': norm_split,
                'coco_split': r['split'],
                'group_id': r['key'],
                'source_group_id': f"{norm_split}:{r['original_image_id']}",
                'key': r['key'],
                'prefix': PREFIX,
                'suffix': text,
            }
        )

    final_dir = run_dir / 'approved_multimodal'
    final_dir.mkdir(parents=True, exist_ok=True)
    columns = [
        'image_path',
        'masked_image_path',
        'text',
        'label',
        'raw_category',
        'split',
        'coco_split',
        'group_id',
        'source_group_id',
        'key',
        'prefix',
        'suffix',
    ]
    pd.DataFrame(output, columns=columns).to_csv(final_dir / 'multimodal.csv', index=False, encoding='utf-8-sig')

    for norm_split in ('train', 'val', 'test'):
        subset = [r for r in output if r['split'] == norm_split]
        jsonl_path = final_dir / f'{norm_split}.jsonl'
        msg_path = final_dir / f'{norm_split}_messages.jsonl'
        with jsonl_path.open('w', encoding='utf-8') as f_out, msg_path.open('w', encoding='utf-8') as g_out:
            for item in subset:
                f_out.write(json.dumps(item, ensure_ascii=False) + '\n')
                msg = {
                    'messages': [
                        {
                            'role': 'user',
                            'content': [
                                {'type': 'image', 'image': item['image_path']},
                                {'type': 'text', 'text': PREFIX},
                            ],
                        },
                        {
                            'role': 'assistant',
                            'content': [{'type': 'text', 'text': item['suffix']}],
                        },
                    ]
                }
                g_out.write(json.dumps(msg, ensure_ascii=False) + '\n')

    print(f'Approved multimodal samples: {len(output)} / {len(records)}')
    if not output:
        print('Chưa có nhãn đã duyệt. Sửa review.csv rồi chạy lại.')
    return output


def check_exact_split_leakage(
    splits: dict[str, Path],
    rows: list[dict[str, Any]],
    out_path: Path,
) -> dict[str, list[str]]:
    """Bước 6: Kiểm tra ảnh gốc trùng pixel chính xác xuyên qua các tập train/val/test."""
    seen: dict[str, set[str]] = defaultdict(set)
    checked: set[tuple[str, str]] = set()

    for r in rows:
        key = (str(r['split']), str(r['original_file']))
        if key in checked:
            continue
        checked.add(key)
        img_path = splits[r['split']] / str(r['original_file'])
        if img_path.is_file():
            im = load_rgb_image(img_path)
            digest = hashlib.sha256(str(im.shape).encode('utf-8') + im.tobytes()).hexdigest()
            seen[digest].add(normalize_split(r['split']))

    conflicts = {k: sorted(v) for k, v in seen.items() if len(v) > 1}
    dump_json(out_path, conflicts)
    print('Cross-split exact duplicate groups:', len(conflicts))
    if conflicts:
        print('CẢNH BÁO: Phát hiện ảnh gốc trùng giữa các split! Đặt SPLIT_MODE="rebuild" trong src/image.py khi huấn luyện.')
    return conflicts


# ==============================================================================
# 7. HÀM ĐIỀU PHỐI CHÍNH (MAIN PIPELINE)
# ==============================================================================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='RiceSense COCO -> ROI -> Symptom -> Multimodal Pipeline')
    parser.add_argument('--coco-root', type=str, default=None, help='Đường dẫn thư mục .coco nguồn')
    parser.add_argument('--out-dir', type=str, default=None, help='Thư mục lưu kết quả đầu ra')
    parser.add_argument('--limit', type=int, default=None, help='Giới hạn số crop mỗi split để chạy thử nhanh')
    parser.add_argument(
        '--skip-detector',
        action='store_true',
        help='Chỉ chạy tách ROI COCO + kiểm tra rò rỉ (hoặc dùng lại predictions đã có), bỏ qua nạp GroundingDINO+SAM',
    )
    parser.add_argument(
        '--separate-prompts',
        action='store_true',
        help='Chạy riêng từng câu prompt trong ONTOLOGY thay vì gộp chung 1 lượt',
    )
    parser.add_argument(
        '--local-files-only',
        action='store_true',
        help='Chỉ nạp trọng số mô hình từ bộ nhớ đệm cục bộ (offline)',
    )
    args, _ = parser.parse_known_args()
    return args


def main() -> None:
    args = parse_args()
    coco_root, out_dir = resolve_paths(args.coco_root, args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    env_limit = os.environ.get('RICESENSE_LIMIT', '').strip()
    limit: int | None = args.limit if args.limit is not None else (int(env_limit) if env_limit else None)

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    if device == 'cpu':
        torch.set_num_threads(min(16, os.cpu_count() or 8))
    print(f'Device: {device}')
    print(f'COCO Root: {coco_root}')
    print(f'Output Dir: {out_dir}')

    if not coco_root.is_dir():
        raise FileNotFoundError(f'Không tìm thấy thư mục dữ liệu COCO tại: {coco_root}')

    splits = {
        p.name: p
        for p in sorted(coco_root.iterdir())
        if p.is_dir() and (p / '_annotations.coco.json').exists()
    }
    if not ('train' in splits and ('valid' in splits or 'val' in splits) and 'test' in splits):
        raise ValueError(f'Thư mục COCO thiếu train/valid(val)/test: {list(splits.keys())}')
    if 'val' in splits and 'valid' in splits:
        raise ValueError('Chỉ giữ một tập validation (val hoặc valid)')

    # --- Bước 1: Tách vùng ROI từ COCO và lưu manifest chuẩn dự án ---
    rows: list[dict[str, Any]] = []
    for split, folder in splits.items():
        rows.extend(prepare_split_crops(split, folder, out_dir, limit=limit))
    if not rows:
        raise RuntimeError('Không tạo được crop nào từ dữ liệu COCO.')

    crops_df = pd.DataFrame(rows)
    if limit is None:
        crops_df.to_csv(out_dir / 'crop_mapping.csv', index=False, encoding='utf-8-sig')
        image_manifest = pd.DataFrame(
            {
                'group_id': crops_df['group_id'],
                'source_group_id': crops_df['source_group_id'],
                'label': crops_df['parent_category'],
                'image_path': crops_df['masked'],
                'raw_image_path': crops_df['raw'],
                'split': crops_df['project_split'],
            }
        )
        image_manifest.to_csv(out_dir / 'images_crops_manifest.csv', index=False, encoding='utf-8-sig')

    print('\nThống kê số lượng ROI crop theo split và lớp chuẩn dự án:')
    print(crops_df.groupby(['project_split', 'parent_category']).size())

    # --- Bước 6 (kiểm tra sớm trên ảnh gốc): Kiểm tra trùng ảnh giữa các split ---
    signature = hashlib.sha256(
        json.dumps(
            [DINO_MODEL_ID, SAM_MODEL_ID, ONTOLOGY, BOX_THRESHOLD, TEXT_THRESHOLD, MIN_AREA, MIN_INSIDE]
        ).encode('utf-8')
    ).hexdigest()[:12]
    run_dir = out_dir / 'runs' / signature
    (run_dir / 'predictions').mkdir(parents=True, exist_ok=True)
    if not (run_dir / 'exact_split_conflicts.json').is_file():
        check_exact_split_leakage(splits, rows, run_dir / 'exact_split_conflicts.json')

    # --- Bước 2: Chạy Grounding DINO + SAM ---
    selected: list[dict[str, Any]] = []
    for split in splits:
        subset = [r for r in rows if r['split'] == split]
        selected.extend(subset if limit is None else subset[:limit])

    pending_rows = [r for r in selected if not (run_dir / 'predictions' / f"{r['key']}.json").exists()]
    if pending_rows and not args.skip_detector:
        bundle = load_grounding_sam(device, local_files_only=args.local_files_only)
        if bundle is None:
            print(
                '\n[Lưu ý] Thư viện `transformers` chưa được cài đặt trên môi trường hiện tại nên bỏ qua Bước 2 '
                '(Grounding DINO + SAM).\n'
                '-> Bước 1 (tách ROI nền đen + xuất `crop_mapping.csv` & `images_crops_manifest.csv` cho `src/image.py`) '
                'đã hoàn tất 100%.\n'
                '-> Để chạy thêm Bước 2-5 sinh nhãn triệu chứng tự động, hãy cài đặt:\n'
                '   pip install "transformers==4.51.3"\n'
                '   hoặc chạy file này trên Google Colab GPU.'
            )
        else:
            for row in tqdm(selected, desc='Bước 2 - Grounding DINO + SAM'):
                pred_path = run_dir / 'predictions' / f"{row['key']}.json"
                if pred_path.exists():
                    continue
                try:
                    preds = predict_symptoms_for_crop(
                        row,
                        bundle,
                        device,
                        separate_prompts=args.separate_prompts,
                    )
                    dump_json(pred_path, {'row': row, 'detections': preds})
                except Exception as exc:
                    print(row['key'], repr(exc))
                    if torch.cuda.is_available():
                        torch.cuda.empty_cache()

    pred_files = sorted((run_dir / 'predictions').glob('*.json'))
    if not pred_files:
        return

    records = [json.loads(p.read_text(encoding='utf-8')) for p in pred_files]

    # --- Bước 3: Tạo ảnh Overlay & review.csv ---
    review = build_overlays_and_review(run_dir, records)
    if review:
        print(pd.DataFrame(review).groupby(['project_split', 'status']).size())

    # --- Bước 4: Xuất COCO & YOLO (detection + segmentation) ---
    export_proposed_coco_and_yolo(run_dir, splits, records)

    # --- Bước 5: Xuất dữ liệu Multimodal chuẩn hóa ---
    export_approved_multimodal(run_dir, records)


if __name__ == '__main__':
    main()
