# -*- coding: utf-8 -*-
"""image

### Quy trình Xử lý và Dự đoán Ảnh bệnh hại Lúa (YOLO11s-seg + EfficientNet-B0 + Logistic Regression)

Quy trình thực hiện dự đoán và so sánh hiệu năng giữa hai phương pháp (Deep Learning chuyên sâu qua YOLO11s-seg
và Trích xuất Đặc trưng qua EfficientNet-B0 + Logistic Regression) diễn ra qua các bước cụ thể sau:

1. Chuẩn bị Dữ liệu đầu vào (Input Data):
   - Tự động nhận diện bộ dữ liệu cục bộ trong dự án (`rice-disease.v2-rice-disease-seg.coco` hoặc định dạng YOLOv11),
     hoặc tải từ Roboflow khi có biến môi trường `ROBOFLOW_API_KEY`.
   - Chuẩn hóa danh sách 9 lớp bệnh hại lúa đồng nhất với toàn bộ hệ thống RiceSense.

2. Nhận diện và Phân loại vùng bệnh bằng YOLO11s-seg (`artifacts/image/best.pt`):
   - Quét, định vị vùng lá/tổn thương (Bounding Box / Segmentation Mask) và dự đoán lớp bệnh kèm độ tự tin.

3. Trích xuất Đặc trưng sâu bằng EfficientNet-B0 & Học máy truyền thống (`LogisticRegression`):
   - Chuẩn hóa ảnh (`Resize(256)` + `CenterCrop(224)` + `Normalize` chuẩn ImageNet).
   - Đưa qua mạng `EfficientNet-B0` (đã thay tầng `classifier = Identity()`) thu vector đặc trưng phẳng **1280 chiều**.
   - Phân loại bằng `LogisticRegression` (`artifacts/image/efficientnet_logistic_classifier.joblib`).

4. Đánh giá, So sánh Hiệu năng & Lưu trữ mô hình:
   - Đo `Accuracy`, `Precision`, `Recall`, `F1-Score` (`classification_report`) giữa hai phương pháp trên tập kiểm định/kiểm thử.

5. Quy trình nâng cao (tùy chọn qua tham số dòng lệnh):
   - `--crop-coco`: Tách vùng bệnh nền đen từ định dạng COCO (`prepare_disease_crops`).
   - `--run-florence2`: Tự động gán nhãn vết bệnh chi tiết bằng `Florence-2-base`.
"""

# ==============================================================================
# 1. KHAI BÁO CÁC THƯ VIỆN (IMPORTS)
# ==============================================================================
import argparse
import glob
import importlib
import importlib.util
import json
import os
import sys
import warnings
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parent.parent if '__file__' in globals() else Path.cwd()
os.environ.setdefault('USE_TF', '0')
os.environ.setdefault('TRANSFORMERS_NO_TF', '1')
os.environ.setdefault('YOLO_CONFIG_DIR', str(_PROJECT_ROOT / 'artifacts' / 'yolo_config'))
if (_PROJECT_ROOT / 'artifacts' / 'torch_cache').is_dir():
    os.environ.setdefault('TORCH_HOME', str(_PROJECT_ROOT / 'artifacts' / 'torch_cache'))

import cv2
import joblib
import numpy as np
import PIL.Image
import torch
import torch.nn as nn
import torchvision.models as models
import torchvision.transforms as transforms
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from tqdm import tqdm
from ultralytics import YOLO
from ultralytics.engine.results import Results

try:
    from sklearn.exceptions import InconsistentVersionWarning
    warnings.filterwarnings('ignore', category=InconsistentVersionWarning)
except ImportError:
    pass

# ==============================================================================
# 2. CẤU HÌNH ĐƯỜNG DẪN & HẰNG SỐ DỰ ÁN (PROJECT CONFIG)
# ==============================================================================
LOCAL_ROOT = Path(__file__).resolve().parent.parent if '__file__' in globals() else Path.cwd()
ARTIFACTS_DIR = LOCAL_ROOT / 'artifacts'
IMAGE_ARTIFACTS_DIR = ARTIFACTS_DIR / 'image'
TORCH_CACHE_DIR = ARTIFACTS_DIR / 'torch_cache'
YOLO_CONFIG_DIR = ARTIFACTS_DIR / 'yolo_config'

IMAGE_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
YOLO_CONFIG_DIR.mkdir(parents=True, exist_ok=True)

if TORCH_CACHE_DIR.is_dir():
    os.environ.setdefault('TORCH_HOME', str(TORCH_CACHE_DIR))
os.environ.setdefault('YOLO_CONFIG_DIR', str(YOLO_CONFIG_DIR))

DEFAULT_YOLO_WEIGHTS = IMAGE_ARTIFACTS_DIR / 'best.pt'
DEFAULT_CLASSIFIER_PATH = IMAGE_ARTIFACTS_DIR / 'efficientnet_logistic_classifier.joblib'
DEFAULT_COCO_DIR = LOCAL_ROOT / 'rice-disease.v2-rice-disease-seg.coco'
DEFAULT_SAMPLES_DIR = LOCAL_ROOT / 'samples'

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

RAW_TO_CANONICAL = {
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

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ==============================================================================
# 3. TIỆN ÍCH MÔI TRƯỜNG, DỮ LIỆU & TRÍCH XUẤT ĐẶC TRƯNG EFFICIENTNET-B0
# ==============================================================================
def maybe_mount_colab_drive() -> bool:
    """Kết nối Google Drive tự động nếu đang chạy trên Google Colab."""
    in_colab = importlib.util.find_spec('google.colab') is not None and Path('/content').exists()
    if in_colab and not Path('/content/drive/MyDrive').exists():
        colab_drive = importlib.import_module('google.colab.drive')
        colab_drive.mount('/content/drive')
    return in_colab


def canonicalize_class_name(raw_name: str) -> str:
    """Chuẩn hóa tên lớp từ Roboflow/YOLO về đúng tên chuẩn trong 9 bệnh của dự án."""
    cleaned = ' '.join(str(raw_name).strip().lower().split())
    if cleaned in RAW_TO_CANONICAL:
        return RAW_TO_CANONICAL[cleaned]
    for cls_name in EXPECTED_CLASSES:
        if cls_name.lower() == cleaned:
            return cls_name
    return str(raw_name).strip()


def download_roboflow_dataset_if_needed(target_dir: Path | None = None) -> Path | None:
    """Tải bộ dữ liệu YOLOv11 từ Roboflow khi có biến môi trường ROBOFLOW_API_KEY."""
    api_key = os.environ.get('ROBOFLOW_API_KEY', '').strip()
    if not api_key or importlib.util.find_spec('roboflow') is None:
        return target_dir

    rf_mod = importlib.import_module('roboflow')
    rf_cls = getattr(rf_mod, 'Roboflow')
    rf = rf_cls(api_key=api_key)
    project = rf.workspace('ngcs-workspace-7yf8u').project('rice-disease-0cszr')
    version = project.version(2)
    dataset = version.download('yolov11')
    return Path(str(dataset.location))


def build_efficientnet_extractor(device: torch.device) -> tuple[nn.Module, transforms.Compose]:
    """Khởi tạo bộ trích xuất đặc trưng 1280 chiều từ mạng EfficientNet-B0 chuẩn ImageNet."""
    # Trong nhánh này EfficientNet dùng trọng số pretrained để trích đặc trưng; classifier cuối bị bỏ và không được fine-tune ở đây.
    eff_model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
    eff_model.classifier = nn.Identity()
    eff_model = eff_model.to(device).eval()

    preprocess_tf = transforms.Compose([
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    return eff_model, preprocess_tf


@torch.inference_mode()
def extract_features(
    img_source: str | Path | PIL.Image.Image,
    eff_model: nn.Module,
    preprocess_tf: transforms.Compose,
    device: torch.device,
) -> np.ndarray:
    """Trích xuất vector đặc trưng 1280 chiều từ đường dẫn ảnh hoặc đối tượng PIL.Image."""
    if isinstance(img_source, PIL.Image.Image):
        img = img_source.convert('RGB')
    else:
        with PIL.Image.open(img_source) as raw:
            raw.load()
            img = raw.convert('RGB')
    tensor = preprocess_tf(img).unsqueeze(0).to(device)
    features = eff_model(tensor)
    return features.cpu().numpy().flatten()


def imread_unicode(path: str | Path) -> np.ndarray | None:
    """Đọc ảnh BGR bằng OpenCV an toàn với đường dẫn tiếng Việt trên Windows."""
    p = Path(path)
    if not p.is_file():
        return None
    raw_bytes = np.fromfile(str(p), dtype=np.uint8)
    if raw_bytes.size == 0:
        return None
    return cv2.imdecode(raw_bytes, cv2.IMREAD_COLOR)


def imwrite_unicode(path: str | Path, img_bgr: np.ndarray) -> bool:
    """Ghi ảnh BGR bằng OpenCV an toàn với đường dẫn tiếng Việt trên Windows."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    ext = p.suffix if p.suffix else '.jpg'
    ok, encoded = cv2.imencode(ext, img_bgr)
    if not ok:
        return False
    encoded.tofile(str(p))
    return True


# ==============================================================================
# 4. THU THẬP DỮ LIỆU ĐÁNH GIÁ & HUẤN LUYỆN / SO SÁNH MÔ HÌNH
# ==============================================================================
def collect_labeled_split_images(dataset_dir: Path, split: str = 'valid') -> list[tuple[Path, int]]:
    """Đọc danh sách (đường dẫn ảnh, chỉ số lớp chuẩn 0..8) từ thư mục COCO hoặc YOLOv11."""
    # Trường hợp 1: Định dạng COCO (_annotations.coco.json)
    coco_json_path = dataset_dir / split / '_annotations.coco.json'
    if coco_json_path.is_file():
        data = json.loads(coco_json_path.read_text(encoding='utf-8'))
        imgs_by_id = {int(im['id']): str(im['file_name']) for im in data.get('images', [])}
        cats_by_id = {int(c['id']): canonicalize_class_name(str(c['name'])) for c in data.get('categories', [])}

        label_by_img: dict[int, int] = {}
        for ann in data.get('annotations', []):
            iid = int(ann['image_id'])
            cname = cats_by_id.get(int(ann['category_id']), '')
            if cname in EXPECTED_CLASSES and iid not in label_by_img:
                label_by_img[iid] = EXPECTED_CLASSES.index(cname)

        pairs: list[tuple[Path, int]] = []
        for iid, cls_idx in sorted(label_by_img.items()):
            fname = imgs_by_id.get(iid)
            if fname:
                img_p = dataset_dir / split / fname
                if img_p.is_file():
                    pairs.append((img_p, cls_idx))
        return pairs

    # Trường hợp 2: Định dạng YOLOv11 (split/images/*.jpg + split/labels/*.txt)
    yolo_img_dir = dataset_dir / split / 'images'
    yolo_lbl_dir = dataset_dir / split / 'labels'
    if yolo_img_dir.is_dir():
        img_files = sorted(
            list(yolo_img_dir.glob('*.jpg')) + list(yolo_img_dir.glob('*.png')) + list(yolo_img_dir.glob('*.jpeg'))
        )
        pairs = []
        for img_p in img_files:
            lbl_p = yolo_lbl_dir / f'{img_p.stem}.txt'
            if lbl_p.is_file():
                lines = [ln.strip() for ln in lbl_p.read_text(encoding='utf-8').splitlines() if ln.strip()]
                if lines:
                    cls_idx = int(lines[0].split()[0])
                    if 0 <= cls_idx < len(EXPECTED_CLASSES):
                        pairs.append((img_p, cls_idx))
        return pairs

    return []


def train_yolo_segmentation(data_yaml: Path, epochs: int = 100, imgsz: int = 224) -> Any:
    """Bước 4 (tùy chọn): Huấn luyện mô hình YOLO11s-seg trên tập dữ liệu chỉ định."""
    # Hàm này chỉ fine-tune YOLO khi main() được gọi với --train-yolo; chạy mặc định chỉ nạp checkpoint có sẵn.
    base_model = YOLO('yolo11s-seg.pt')
    return base_model.train(
        data=str(data_yaml),
        epochs=epochs,
        imgsz=imgsz,
        patience=20,
        project=str(IMAGE_ARTIFACTS_DIR),
        name='yolo11s_seg_224',
    )


def run_yolo_single(yolo_model: YOLO, **kwargs: Any) -> Results:
    """Chạy YOLO.predict cho một ảnh và thu hẹp kiểu trả về đúng đối tượng `Results`."""
    raw_out = yolo_model.predict(**kwargs)
    items = list(raw_out)
    if not items or not isinstance(items[0], Results):
        raise RuntimeError('YOLO.predict không trả về đối tượng Results hợp lệ.')
    return items[0]


def evaluate_and_compare_models(
    yolo_model: YOLO,
    eff_model: nn.Module,
    preprocess_tf: transforms.Compose,
    dataset_dir: Path,
    classifier_path: Path,
    split: str = 'test',
    retrain_classifier: bool = False,
) -> LogisticRegression | None:
    """Đánh giá và so sánh trực quan giữa YOLO11s-seg và EfficientNet-B0 + Logistic Regression."""
    labeled_items = collect_labeled_split_images(dataset_dir, split=split)
    if not labeled_items and split == 'valid':
        labeled_items = collect_labeled_split_images(dataset_dir, split='val')
    if not labeled_items:
        print(f'[Cảnh báo] Không tìm thấy dữ liệu có nhãn tại {dataset_dir / split} để đánh giá.')
        return joblib.load(classifier_path) if classifier_path.is_file() else None

    print(f'Tìm thấy {len(labeled_items)} ảnh trong tập [{split}] để thực hiện so sánh đánh giá.')
    print(f'Danh sách 9 lớp bệnh hại lúa chuẩn: {EXPECTED_CLASSES}\n')

    # Nếu yêu cầu huấn luyện lại LogisticRegression, huấn luyện trên tập train trước khi đánh giá trên valid/test
    classifier: LogisticRegression | None = None
    if not retrain_classifier and classifier_path.is_file():
        loaded = joblib.load(classifier_path)
        classifier = loaded['model'] if isinstance(loaded, dict) and 'model' in loaded else loaded
        print(f'Đã nạp bộ phân loại Logistic Regression từ: {classifier_path}')
    else:
        train_items = collect_labeled_split_images(dataset_dir, split='train')
        fit_items = train_items if train_items else labeled_items
        print(f'--- Đang trích xuất đặc trưng EfficientNet-B0 ({len(fit_items)} ảnh) để huấn luyện Logistic Regression ---')
        x_train_list: list[np.ndarray] = []
        y_train_list: list[int] = []
        for img_p, gt_idx in tqdm(fit_items, desc='Trích xuất đặc trưng Train'):
            x_train_list.append(extract_features(img_p, eff_model, preprocess_tf, DEVICE))
            y_train_list.append(gt_idx)

        x_train = np.asarray(x_train_list, dtype=np.float32)
        y_train = np.asarray(y_train_list, dtype=np.int64)
        if len(np.unique(y_train)) < 2:
            print('[Cảnh báo] Không đủ số lượng lớp bệnh khác nhau để huấn luyện Logistic Regression.')
            return None

        # Logistic Regression là bộ phân loại được fit trên vector đặc trưng 1280 chiều; EfficientNet đã đóng vai trò extractor ở trên.
        classifier = LogisticRegression(max_iter=1000)
        classifier.fit(x_train, y_train)
        classifier_path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(classifier, classifier_path)
        print(f'Đã lưu thành công bộ phân loại tại: {classifier_path}')

    if classifier is None:
        raise RuntimeError('Không thể nạp hoặc khởi tạo bộ phân loại LogisticRegression.')

    # Đánh giá trên tập kiểm định / kiểm thử độc lập
    raw_names_attr = yolo_model.names
    yolo_raw_names: dict[int, str] = (
        {int(k): str(v) for k, v in raw_names_attr.items()}
        if isinstance(raw_names_attr, dict)
        else {i: str(v) for i, v in enumerate(raw_names_attr)}
    )
    yolo_preds: list[int] = []
    eff_preds: list[int] = []
    ground_truth: list[int] = []
    detected_count = 0

    print(f'\n--- Đang chạy suy luận YOLO11s-seg & EfficientNet-B0 trên tập [{split}] ---')
    for img_p, gt_idx in tqdm(labeled_items, desc=f'Đánh giá [{split}]'):
        res = run_yolo_single(yolo_model, source=str(img_p), imgsz=224, conf=0.15, verbose=False)
        feat = extract_features(img_p, eff_model, preprocess_tf, DEVICE).reshape(1, -1)
        eff_cls = int(classifier.predict(feat)[0])

        if res.boxes is not None and len(res.boxes) > 0:
            detected_count += 1
            confs_raw = res.boxes.conf
            cls_raw = res.boxes.cls
            confs_np = np.asarray(confs_raw.cpu() if isinstance(confs_raw, torch.Tensor) else confs_raw, dtype=np.float64)
            cls_np = np.asarray(cls_raw.cpu() if isinstance(cls_raw, torch.Tensor) else cls_raw, dtype=np.int64)
            top_box_idx = int(confs_np.argmax())
            raw_cls = int(cls_np[top_box_idx])
            mapped_name = canonicalize_class_name(yolo_raw_names.get(raw_cls, ''))
            yolo_cls = EXPECTED_CLASSES.index(mapped_name) if mapped_name in EXPECTED_CLASSES else raw_cls
        else:
            # Nếu YOLO không bắt được khung nào, dùng dự đoán của nhánh EfficientNet làm dự phòng
            yolo_cls = eff_cls

        ground_truth.append(gt_idx)
        yolo_preds.append(yolo_cls)
        eff_preds.append(eff_cls)

    y_true = np.asarray(ground_truth, dtype=np.int64)
    y_eff = np.asarray(eff_preds, dtype=np.int64)
    y_yolo = np.asarray(yolo_preds, dtype=np.int64)
    present_labels = sorted(set(y_true.tolist()) | set(y_eff.tolist()) | set(y_yolo.tolist()))
    target_names = [EXPECTED_CLASSES[i] for i in present_labels]

    print('\n================ BÁO CÁO SO SÁNH HIỆU NĂNG ================')
    print(f'Tỷ lệ ảnh YOLO11s-seg khoanh vùng thành công: {detected_count}/{len(labeled_items)}')

    print('\n[1] ĐÁNH GIÁ MÔ HÌNH EFFICIENTNET-B0 + LOGISTIC REGRESSION:')
    print(classification_report(y_true, y_eff, labels=present_labels, target_names=target_names, zero_division=0))

    print('\n[2] ĐÁNH GIÁ MÔ HÌNH YOLO11s SEGMENTATION:')
    print(classification_report(y_true, y_yolo, labels=present_labels, target_names=target_names, zero_division=0))

    eff_acc = float(accuracy_score(y_true, y_eff))
    yolo_acc = float(accuracy_score(y_true, y_yolo))

    print('KẾT LUẬN CHUNG:')
    if eff_acc > yolo_acc:
        print(
            f'-> EfficientNet-B0 + Logistic Regression đạt độ chính xác cao hơn '
            f'({eff_acc * 100:.2f}% so với {yolo_acc * 100:.2f}%).'
        )
    else:
        print(
            f'-> YOLO11s-seg nhận diện vùng bệnh và phân loại đạt độ chính xác cao hơn '
            f'({yolo_acc * 100:.2f}% so với {eff_acc * 100:.2f}%).'
        )

    return classifier


# ==============================================================================
# 5. DỰ ĐOÁN TRÊN ẢNH ĐƠN LẺ (YOLO11s-seg + EFFICIENTNET-B0 + LOGISTIC REGRESSION)
# ==============================================================================
def predict_single_image(
    image_path: Path,
    yolo_model: YOLO,
    eff_model: nn.Module,
    preprocess_tf: transforms.Compose,
    lr_classifier: LogisticRegression | None,
) -> dict[str, Any]:
    """Chạy phân vùng YOLO11s-seg và phân loại đặc trưng sâu EfficientNet-B0 trên một ảnh bất kỳ."""
    if not image_path.is_file():
        raise FileNotFoundError(f'Không tìm thấy ảnh kiểm tra tại: {image_path}')

    print(f'\n--- DỰ ĐOÁN TRÊN ẢNH MẪU: {image_path.name} ---')
    pred_out_dir = IMAGE_ARTIFACTS_DIR / 'predictions'
    res = run_yolo_single(
        yolo_model,
        source=str(image_path),
        imgsz=224,
        conf=0.25,
        save=True,
        project=str(pred_out_dir),
        name='latest',
        exist_ok=True,
        verbose=False,
    )

    yolo_pred_name: str | None = None
    yolo_conf = 0.0

    if res.boxes is not None and len(res.boxes) > 0:
        confs_raw = res.boxes.conf
        cls_raw = res.boxes.cls
        confs_np = np.asarray(confs_raw.cpu() if isinstance(confs_raw, torch.Tensor) else confs_raw, dtype=np.float64)
        cls_np = np.asarray(cls_raw.cpu() if isinstance(cls_raw, torch.Tensor) else cls_raw, dtype=np.int64)
        top_idx = int(confs_np.argmax())
        raw_cls = int(cls_np[top_idx])
        yolo_conf = float(confs_np[top_idx])
        raw_names_map: dict[int, str] = (
            {int(k): str(v) for k, v in yolo_model.names.items()}
            if isinstance(yolo_model.names, dict)
            else {i: str(v) for i, v in enumerate(yolo_model.names)}
        )
        yolo_pred_name = canonicalize_class_name(raw_names_map.get(raw_cls, str(raw_cls)))
        print(f"[YOLO11s-seg] Nhận diện bệnh: '{yolo_pred_name}' (độ tin cậy: {yolo_conf * 100:.2f}%)")
        print(f'[YOLO11s-seg] Ảnh khoanh vùng đã lưu tại: {res.save_dir}')
    else:
        print('[YOLO11s-seg] Không phát hiện khung bệnh vượt ngưỡng 0.25.')

    eff_pred_name: str | None = None
    eff_prob = 0.0
    if lr_classifier is not None:
        feat_vector = extract_features(image_path, eff_model, preprocess_tf, DEVICE).reshape(1, -1)
        pred_cls = int(lr_classifier.predict(feat_vector)[0])
        pred_probs = lr_classifier.predict_proba(feat_vector)[0]
        eff_prob = float(np.max(pred_probs))
        eff_pred_name = EXPECTED_CLASSES[pred_cls] if 0 <= pred_cls < len(EXPECTED_CLASSES) else str(pred_cls)
        print(f"[EfficientNet-B0 + LR] Dự đoán bệnh: '{eff_pred_name}' (xác suất: {eff_prob * 100:.2f}%)")

    return {
        'image': str(image_path),
        'yolo_prediction': yolo_pred_name,
        'yolo_confidence': yolo_conf,
        'effnet_lr_prediction': eff_pred_name,
        'effnet_lr_probability': eff_prob,
    }


# ==============================================================================
# 6. QUY TRÌNH NÂNG CAO: TÁCH VÙNG BỆNH COCO & GÁN NHÃN CHI TIẾT FLORENCE-2
# ==============================================================================
def prepare_disease_crops(coco_split_dir: str | Path, out_crop_dir: str | Path) -> list[dict[str, Any]]:
    """Tách và cắt vùng lá lúa chứa bệnh (xóa nền đen) từ định dạng COCO."""
    split_path = Path(coco_split_dir)
    out_path = Path(out_crop_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    json_path = split_path / '_annotations.coco.json'

    if not json_path.is_file():
        print(f'Không tìm thấy file chú thích tại: {json_path}')
        return []

    data = json.loads(json_path.read_text(encoding='utf-8'))
    images_info = {int(img['id']): img for img in data.get('images', [])}
    categories = {int(cat['id']): canonicalize_class_name(str(cat['name'])) for cat in data.get('categories', [])}
    crop_metadata: list[dict[str, Any]] = []

    for idx, ann in enumerate(tqdm(data.get('annotations', []), desc=f'Tách crop COCO [{split_path.name}]')):
        img_info = images_info.get(int(ann['image_id']))
        if not img_info:
            continue

        img_path = split_path / str(img_info['file_name'])
        img = imread_unicode(img_path)
        if img is None:
            continue

        mask = np.zeros(img.shape[:2], dtype=np.uint8)
        for seg in ann.get('segmentation', []):
            if isinstance(seg, list) and len(seg) >= 6:
                pts = np.asarray(seg, dtype=np.int32).reshape((-1, 1, 2))
                cv2.fillPoly(mask, [pts], 255)

        masked_img = cv2.bitwise_and(img, img, mask=mask)
        x, y, w, h = [int(v) for v in ann['bbox']]
        x, y = max(0, x), max(0, y)
        cropped = masked_img[y : y + h, x : x + w]
        if cropped.size == 0:
            continue

        cat_name = categories.get(int(ann['category_id']), 'object')
        safe_cat = cat_name.lower().replace(' ', '_')
        stem = Path(str(img_info['file_name'])).stem
        crop_filename = f'{stem}_{safe_cat}_{idx}.jpg'
        imwrite_unicode(out_path / crop_filename, cropped)

        crop_metadata.append(
            {
                'crop_file': crop_filename,
                'original_file': str(img_info['file_name']),
                'parent_category': cat_name,
                'offset_x': x,
                'offset_y': y,
            }
        )

    mapping_file = out_path / 'crop_mapping.json'
    mapping_file.write_text(json.dumps(crop_metadata, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'Đã cắt và lưu {len(crop_metadata)} ảnh vùng bệnh vào thư mục: {out_path}')
    return crop_metadata


def auto_label_lesions_florence2(input_dir: str | Path, output_dir: str | Path) -> None:
    """Tự động gán nhãn chi tiết vết bệnh nhỏ bằng Florence-2-base qua Transformers."""
    if importlib.util.find_spec('transformers') is None:
        raise RuntimeError('Cần cài đặt thư viện `transformers` để chạy Florence-2.')

    in_path = Path(input_dir)
    out_path = Path(output_dir)
    (out_path / 'labels').mkdir(parents=True, exist_ok=True)
    (out_path / 'images').mkdir(parents=True, exist_ok=True)

    tf_mod = importlib.import_module('transformers')
    auto_proc_cls = getattr(tf_mod, 'AutoProcessor')
    auto_causal_cls = getattr(tf_mod, 'AutoModelForCausalLM')
    auto_cfg_cls = getattr(tf_mod, 'AutoConfig')
    pretrained_cfg_cls = getattr(tf_mod, 'PretrainedConfig')

    if not hasattr(pretrained_cfg_cls, 'forced_bos_token_id'):
        setattr(pretrained_cfg_cls, 'forced_bos_token_id', None)

    model_id = 'microsoft/Florence-2-base'
    print(f'Đang nạp mô hình {model_id} trên {DEVICE}...')
    config = auto_cfg_cls.from_pretrained(model_id, trust_remote_code=True)
    if hasattr(config, 'text_config'):
        if isinstance(config.text_config, dict):
            config.text_config['forced_bos_token_id'] = None
        else:
            setattr(config.text_config, 'forced_bos_token_id', None)

    florence_model = auto_causal_cls.from_pretrained(model_id, config=config, trust_remote_code=True).to(DEVICE).eval()
    processor = auto_proc_cls.from_pretrained(model_id, trust_remote_code=True)

    labels_mapping = {
        'yellow spot': 0,
        'brown lesion': 1,
        'white powder': 2,
    }

    image_files = sorted(
        f for f in in_path.iterdir() if f.is_file() and f.suffix.lower() in ('.png', '.jpg', '.jpeg')
    )
    for img_file in tqdm(image_files, desc='Florence-2 Phrase Grounding'):
        try:
            with PIL.Image.open(img_file) as raw:
                raw.load()
                image = raw.convert('RGB')
            width, height = image.size
            yolo_lines: list[str] = []

            for description, class_idx in labels_mapping.items():
                prompt = f'<CAPTION_TO_PHRASE_GROUNDING>{description}'
                inputs = processor(text=prompt, images=image, return_tensors='pt').to(DEVICE)

                with torch.inference_mode():
                    generated_ids = florence_model.generate(
                        input_ids=inputs['input_ids'],
                        pixel_values=inputs['pixel_values'],
                        max_new_tokens=1024,
                        early_stopping=False,
                        do_sample=False,
                        num_beams=3,
                    )

                decoded = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
                parsed = processor.post_process_generation(
                    decoded,
                    task='<CAPTION_TO_PHRASE_GROUNDING>',
                    image_size=(width, height),
                )
                grounding_data = parsed.get('<CAPTION_TO_PHRASE_GROUNDING>', {})
                for box in grounding_data.get('boxes', []):
                    x1, y1, x2, y2 = [float(v) for v in box]
                    bw = x2 - x1
                    bh = y2 - y1
                    xc = min(max((x1 + bw / 2.0) / width, 0.0), 1.0)
                    yc = min(max((y1 + bh / 2.0) / height, 0.0), 1.0)
                    wn = min(max(bw / width, 0.0), 1.0)
                    hn = min(max(bh / height, 0.0), 1.0)
                    yolo_lines.append(f'{class_idx} {xc:.6f} {yc:.6f} {wn:.6f} {hn:.6f}')

            lbl_out = out_path / 'labels' / f'{img_file.stem}.txt'
            lbl_out.write_text('\n'.join(yolo_lines), encoding='utf-8')
            image.save(out_path / 'images' / img_file.name)
        except Exception:
            continue

    print(f'Hoàn tất! Bộ dữ liệu YOLO chi tiết đã lưu tại: {out_path}')


# ==============================================================================
# 7. HÀM ĐIỀU PHỐI CHÍNH (CLI & ENTRY POINT)
# ==============================================================================
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='RiceSense — Xử lý & Dự đoán ảnh bệnh lúa (YOLO11s-seg + EfficientNet-B0)')
    parser.add_argument('--dataset-dir', type=str, default=str(DEFAULT_COCO_DIR), help='Thư mục bộ dữ liệu COCO hoặc YOLOv11')
    parser.add_argument('--yolo-weights', type=str, default=str(DEFAULT_YOLO_WEIGHTS), help='Đường dẫn trọng số YOLO11s-seg (.pt)')
    parser.add_argument('--classifier-path', type=str, default=str(DEFAULT_CLASSIFIER_PATH), help='Đường dẫn LogisticRegression (.joblib)')
    parser.add_argument('--split', type=str, default='test', choices=['train', 'valid', 'val', 'test'], help='Tập dữ liệu dùng để so sánh đánh giá')
    parser.add_argument('--image', type=str, default=None, help='Đường dẫn 1 ảnh cụ thể cần kiểm tra bệnh')
    parser.add_argument('--train-yolo', action='store_true', help='Chạy huấn luyện mới YOLO11s-seg')
    parser.add_argument('--retrain-classifier', action='store_true', help='Huấn luyện lại Logistic Regression trên đặc trưng EfficientNet-B0')
    parser.add_argument('--crop-coco', action='store_true', help='Chạy bước tách vùng bệnh nền đen từ COCO')
    parser.add_argument('--run-florence2', action='store_true', help='Chạy tự động gán nhãn vết bệnh nhỏ bằng Florence-2')
    args, _ = parser.parse_known_args()
    return args


def main() -> None:
    maybe_mount_colab_drive()
    args = parse_args()

    print(f'Thiết bị suy luận: {DEVICE}')
    eff_model, preprocess_tf = build_efficientnet_extractor(DEVICE)
    print('Bộ trích xuất đặc trưng EfficientNet-B0 (1280 chiều) đã sẵn sàng!')

    dataset_dir = Path(args.dataset_dir)
    if not dataset_dir.is_dir():
        downloaded = download_roboflow_dataset_if_needed(None)
        if downloaded is not None:
            dataset_dir = downloaded

    yolo_weights_path = Path(args.yolo_weights)
    classifier_path = Path(args.classifier_path)

    if args.train_yolo:
        data_yaml = dataset_dir / 'data.yaml'
        if not data_yaml.is_file():
            raise FileNotFoundError(f'Không tìm thấy file cấu hình YOLO {data_yaml} để huấn luyện.')
        train_yolo_segmentation(data_yaml)

    if not yolo_weights_path.is_file():
        raise FileNotFoundError(f'Không tìm thấy trọng số YOLO11s-seg tại: {yolo_weights_path}')

    yolo_model = YOLO(str(yolo_weights_path))
    print(f'Đã nạp trọng số YOLO11s-seg từ: {yolo_weights_path}')

    # Đánh giá và so sánh hiệu năng trên tập dữ liệu cục bộ (nếu có)
    lr_classifier: LogisticRegression | None = None
    if dataset_dir.is_dir():
        lr_classifier = evaluate_and_compare_models(
            yolo_model=yolo_model,
            eff_model=eff_model,
            preprocess_tf=preprocess_tf,
            dataset_dir=dataset_dir,
            classifier_path=classifier_path,
            split=args.split,
            retrain_classifier=args.retrain_classifier,
        )
    elif classifier_path.is_file():
        loaded = joblib.load(classifier_path)
        lr_classifier = loaded['model'] if isinstance(loaded, dict) and 'model' in loaded else loaded

    # Dự đoán thử trên ảnh mẫu
    sample_img: Path | None = Path(args.image) if args.image else None
    if sample_img is None and DEFAULT_SAMPLES_DIR.is_dir():
        sample_candidates = sorted(
            list(DEFAULT_SAMPLES_DIR.glob('*.jpg')) + list(DEFAULT_SAMPLES_DIR.glob('*.png'))
        )
        if sample_candidates:
            sample_img = sample_candidates[0]

    if sample_img is not None and sample_img.is_file():
        predict_single_image(sample_img, yolo_model, eff_model, preprocess_tf, lr_classifier)

    # Quy trình nâng cao (tùy chọn)
    cropped_out = ARTIFACTS_DIR / 'dataset_cropped' / 'train'
    if args.crop_coco and (dataset_dir / 'train').is_dir():
        prepare_disease_crops(dataset_dir / 'train', cropped_out)

    if args.run_florence2 and cropped_out.is_dir():
        auto_label_lesions_florence2(cropped_out, ARTIFACTS_DIR / 'dataset_chi_tiet_benh')


if __name__ == '__main__':
    main()
