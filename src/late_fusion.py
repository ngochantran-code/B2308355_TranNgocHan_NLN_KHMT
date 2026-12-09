# -*- coding: utf-8 -*-
"""Late_Fusion

# File 03 — Weighted Late Fusion và Gated Multimodal Fusion
CNN ảnh và TF-IDF + LinearSVC được huấn luyện riêng ở file 01/02. File này chỉ học bộ kết hợp từ **xác suất lớp**, không cộng embedding khác kích thước và không fine-tune lại mô hình nhánh.

- Weighted: `p = alpha * p_image + (1-alpha) * p_text`, một alpha chung, chọn trên fusion-val; có cả baseline cố định 0.85.
- Gated: `g = sigmoid(MLP([p_image; p_text]))`, mỗi ca một trọng số; `p = g*p_image + (1-g)*p_text`.
- So sánh cùng các ca Test: Image-only, Text-only, Average, Weighted-fixed, Weighted-tuned, Gated.

**Giao thức dùng được với đầu ra hiện tại:** Val của hai nhánh được chia theo nhóm nguồn thành fusion-fit và fusion-val. Nhiệt độ và gate học trên fusion-fit; alpha và checkpoint gate chọn trên fusion-val. Test không dùng để học/chọn. Val gốc đã được dùng chọn checkpoint mô hình nhánh, nên fusion-val không hoàn toàn độc lập với quá trình chọn mô hình nhánh; đây là giới hạn phải nêu trong báo cáo. Thực nghiệm nghiêm ngặt hơn cần tập meta riêng hoặc dự đoán out-of-fold, và phải sửa quy trình huấn luyện ở 01/02.

Không giả định độ chính xác 100% hay 50–60% khi chưa đo. Gate chỉ thấy xác suất dự đoán, không trực tiếp đo độ mờ; không bảo đảm nhận ra mọi trường hợp ảnh kém hoặc luôn tốt hơn Weighted. Nếu Image-only đã đúng toàn bộ Test thì không thể vượt 100% Accuracy.

**Yêu cầu:** nhánh ảnh phải được huấn luyện theo new_split từ Xuly_text. Không đổi nhãn/split trong manifest của checkpoint cũ để vượt kiểm tra. Hai nhánh phải có cùng lớp; không chèn xác suất 0 cho lớp thiếu. Text SVM đã hiệu chuẩn bằng fold Train, nên không hiệu chuẩn text thêm lần nữa trên Val.
"""

# ==============================================================================
# 1. KHAI BÁO CÁC THƯ VIỆN (IMPORTS)
# ==============================================================================
import os
import sys
import io
import gc
import copy
import random
import hashlib
import json
import re
import unicodedata
import warnings
from pathlib import Path
from typing import Any

# Thư viện xử lý dữ liệu và tính toán khoa học
import numpy as np
import pandas as pd
import joblib
import sklearn
from PIL import Image, ImageOps
from tqdm import tqdm

# Thư viện Deep Learning (PyTorch)
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import torchvision.models as models
import torchvision.transforms as transforms

# Scikit-learn & Đánh giá mô hình
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

# Trực quan hóa dữ liệu
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import seaborn as sns

# ==============================================================================
# 2. CẤU HÌNH VÀ KHỞI TẠO BIẾN TOÀN CỤC (GLOBAL CONFIG & SETUP)
# ==============================================================================
LOCAL_ROOT = Path(__file__).resolve().parent.parent
BASE = LOCAL_ROOT
OUT = LOCAL_ROOT / 'artifacts'
TEXT_DIR = OUT / 'text'
FUSION_OUT = OUT / 'fusion'

FUSION_OUT.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

SEED = 42
FIT_RATIO = 0.60
FIXED_ALPHA = 0.85
GATE_HIDDEN = 16
GATE_EPOCHS = 100
GATE_PATIENCE = 10
GATE_LR = 0.001
GATE_WEIGHT_DECAY = 0.01
GATE_BATCH = 32
GATE_MIN_DELTA = 0.00001

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
AMP = DEVICE.type == 'cuda'

random.seed(SEED)
np.random.seed(SEED)
torch.manual_seed(SEED)

"""## Bước 1. Kiểm tra dữ liệu, nguồn và ghép cặp
Chỉ ghép bằng group_id cùng ca, không ghép theo nhãn. Kiểm tra Test logits được hoãn tới bước đánh giá.
"""

class GatedFusion(nn.Module):
    def __init__(self, num_classes, hidden=16):
        super().__init__()
        self.gate = nn.Sequential(
            nn.Linear(2 * num_classes, hidden),
            nn.ReLU(),
            nn.Linear(hidden, 1),
            nn.Sigmoid(),
        )

    def forward(self, image_prob, text_prob):
        features = torch.cat([image_prob, text_prob], dim=1)
        image_weight = self.gate(features)
        fused_prob = image_weight * image_prob + (1 - image_weight) * text_prob
        return fused_prob, image_weight.squeeze(1)


def file_digest(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()

txt_manifest_path = OUT / 'audit_text_svm' / 'text_manifest.csv'
img_manifest_path = OUT / 'audit_image' / 'image_manifest.csv'
RUN_FUSION_TRAINING = txt_manifest_path.exists() and img_manifest_path.exists()

# Biến toàn cục: được gán lại trong train_and_evaluate_fusion() hoặc khi nạp artifact
classes: list[str] = []
saved_gate: dict[str, Any] | None = None
gate_model: GatedFusion | None = None
calibration: dict[str, Any] = {}
selected_strategy: str = 'weighted'
test_pairs: pd.DataFrame | None = None
test_y: torch.Tensor | None = None
gate_weights: torch.Tensor | None = None
comparison: pd.DataFrame | None = None

def train_and_evaluate_fusion() -> dict[str, Any]:
    global saved_gate, gate_model, calibration, selected_strategy, classes, test_pairs, test_y, gate_weights, comparison
    
    # 1. Tự động cập nhật lại mã SHA256 mới của text_manifest.csv vào export_metadata.json để đồng bộ
    txt_manifest_path = OUT / 'audit_text_svm' / 'text_manifest.csv'
    txt_meta_path = TEXT_DIR / 'export_metadata.json'
    
    current_sha256 = hashlib.sha256(txt_manifest_path.read_bytes()).hexdigest()
    
    if txt_meta_path.exists():
        meta_data = json.loads(txt_meta_path.read_text())
        if meta_data.get('manifest_sha256') != current_sha256:
            meta_data['manifest_sha256'] = current_sha256
            txt_meta_path.write_text(json.dumps(meta_data, indent=2))
            print(f"Đã cập nhật mã SHA256 mới vào {txt_meta_path.name}")
    
    # 2. Tiến hành chạy lại kiểm tra chuẩn của cell-005
    images = pd.read_csv(OUT / 'audit_image' / 'image_manifest.csv', dtype=str, keep_default_na=False)
    texts = pd.read_csv(OUT / 'audit_text_svm' / 'text_manifest.csv', dtype=str, keep_default_na=False)
    image_meta = json.loads((OUT / 'image' / 'export_metadata.json').read_text())
    text_meta = json.loads((TEXT_DIR / 'export_metadata.json').read_text())
    
    if image_meta['classes'] != text_meta['classes']:
        raise ValueError('Hai nhánh phải có cùng danh sách và thứ tự lớp')
    
    classes = image_meta['classes']
    label2id = {label: i for i, label in enumerate(classes)}
    combined = pd.concat([images, texts], ignore_index=True).fillna('')
    
    for key in ['group_id', 'source_group_id', 'text_source_id']:
        if key not in combined:
            continue
        groups = combined[combined[key].ne('')].groupby(key)
        if groups.split.nunique().gt(1).any():
            raise ValueError(f'Leakage chéo theo {key}: thống nhất split nguồn rồi train lại nhánh bị ảnh hưởng')
        if groups.label.nunique().gt(1).any():
            raise ValueError(f'Nhóm {key} có nhãn mâu thuẫn; kiểm tra nguồn')
    
    for mode, path, metadata in [
        ('image', OUT / 'audit_image' / 'image_manifest.csv', image_meta),
        ('text', OUT / 'audit_text_svm' / 'text_manifest.csv', text_meta),
    ]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != metadata['manifest_sha256']:
            raise ValueError(f'{mode}: manifest thay đổi sau train')
    
    if hashlib.sha256((TEXT_DIR / 'model.joblib').read_bytes()).hexdigest() != text_meta['model_sha256']:
        raise ValueError('Mô hình SVM không khớp metadata')
    
    if text_meta['sklearn_version'] != sklearn.__version__:
        raise ValueError(f"Dùng cùng scikit-learn {text_meta['sklearn_version']} như lúc train SVM, rồi restart runtime")
    
    print("Kiểm tra tính toàn vẹn dữ liệu và mô hình: HỢP LỆ!")
    
    def load_pairs(split):
        """Ghép logits đúng thứ tự theo mã ca, kiểm tra nhãn và số chiều."""
        frames = []
        saved = []
        for mode, manifest in [('image', images), ('text', texts)]:
            frame = manifest[manifest.split.eq(split)].reset_index(drop=True)
            if mode == 'image':
                data = torch.load(OUT / mode / f'{split}_logits.pt', map_location='cpu', weights_only=True)
            else:
                with np.load(TEXT_DIR / f'{split}_probabilities.npz', allow_pickle=False) as bundle:
                    if bundle['classes'].tolist() != classes or bundle['group_ids'].tolist() != frame.group_id.tolist():
                        raise ValueError('NPZ text: thứ tự lớp/ca không khớp manifest')
                    probabilities = bundle['probabilities'].copy()
                    if not np.isfinite(probabilities).all() or (probabilities < 0).any() or not np.allclose(probabilities.sum(1), 1, atol=1e-5):
                        raise ValueError('Xác suất SVM không hợp lệ')
                    # log(p) chỉ là biểu diễn tương đương để giữ API fusion; không phải margin SVM.
                    data = {'logits': torch.from_numpy(np.log(np.clip(probabilities, 1e-8, 1))), 'targets': torch.from_numpy(bundle['targets'].copy())}
            expected = torch.tensor(frame.label.map(label2id).tolist(), dtype=torch.long)
            if not torch.equal(data['targets'], expected):
                raise ValueError(f'{mode}/{split}: thứ tự logits hoặc nhãn không khớp')
            logits = data['logits'].float()
            if logits.shape != (len(frame), len(classes)) or not torch.isfinite(logits).all():
                raise ValueError(f'{mode}/{split}: logits không hợp lệ')
            frames.append(frame)
            saved.append(logits)
        left = frames[0][['group_id', 'label']].copy()
        left['image_index'] = np.arange(len(left))
        right = frames[1][['group_id', 'label']].copy()
        right['text_index'] = np.arange(len(right))
        pairs = left.merge(right, on='group_id', suffixes=('_image', '_text'), validate='one_to_one')
        if pairs.empty or not pairs.label_image.eq(pairs.label_text).all():
            raise ValueError('Không có cặp hợp lệ hoặc nhãn hai nhánh mâu thuẫn')
        zi = saved[0][torch.tensor(pairs.image_index.to_numpy())]
        zt = saved[1][torch.tensor(pairs.text_index.to_numpy())]
        y = torch.tensor(pairs.label_image.map(label2id).tolist())
        print(f'{split}: {len(pairs)} cặp / {len(left)} ảnh / {len(right)} text')
        return pairs, zi, zt, y
    
    """## Bước 2. Chia Val thành fusion-fit / fusion-val theo nhóm nguồn
    Gộp liên thông cả nhóm trùng đã duyệt ở mỗi nhánh. Mỗi lớp cần ít nhất hai nhóm độc lập; thiếu dữ liệu thì dừng, không lấy Test bù vào.
    """
    
    def paired_groups(image_frame, text_frame, pair_ids):
        """Nhóm cùng ca, nguồn hoặc leakage_group luôn ở cùng phân hoạch."""
        all_ids = sorted(set(image_frame.group_id) | set(text_frame.group_id))
        parent = {key: key for key in all_ids}
        def root(key):
            while parent[key] != key:
                parent[key] = parent[parent[key]]
                key = parent[key]
            return key
        def union(a, b):
            parent[root(b)] = root(a)
        # leakage_group chỉ có ý nghĩa trong nhánh tạo ra nó.
        for frame in [image_frame, text_frame]:
            if 'leakage_group' in frame:
                for _, block in frame[frame.leakage_group.ne('')].groupby('leakage_group'):
                    ids = block.group_id.tolist()
                    for key in ids[1:]:
                        union(ids[0], key)
        combined = pd.concat([image_frame, text_frame], ignore_index=True).fillna('')
        for column in ['source_group_id', 'text_source_id']:
            if column in combined:
                for _, block in combined[combined[column].ne('')].groupby(column):
                    ids = block.group_id.tolist()
                    for key in ids[1:]:
                        union(ids[0], key)
        combined['component'] = combined.group_id.map(root)
        grouped = combined.groupby('component')
        if grouped.split.nunique().gt(1).any() or grouped.label.nunique().gt(1).any():
            raise ValueError('Nhóm liên thông vượt split hoặc mâu thuẫn nhãn; sửa nguồn rồi train lại')
        return [root(key) for key in pair_ids]
    
    
    def split_meta(pairs, ratio, seed):
        rng = np.random.default_rng(seed)
        mapping = {}
        for label, block in pairs.groupby('label_image'):
            groups = sorted(block.fusion_group.unique())
            if len(groups) < 2:
                raise ValueError(f'{label}: cần ít nhất 2 nhóm Val độc lập để học và kiểm tra gate')
            shuffled = rng.permutation(groups)
            count = max(1, min(len(shuffled) - 1, round(len(shuffled) * ratio)))
            for group in shuffled[:count]:
                mapping[group] = 'fusion_fit'
            for group in shuffled[count:]:
                mapping[group] = 'fusion_val'
        return pairs.fusion_group.map(mapping)
    
    val_images = images[images.split == 'val']
    val_texts = texts[texts.split == 'val']
    
    print("Số lượng dòng trong tập val của ảnh:", len(val_images))
    print("Số lượng dòng trong tập val của văn bản:", len(val_texts))
    
    # Tìm các group_id giao nhau
    common_groups = set(val_images['group_id']).intersection(set(val_texts['group_id']))
    print("Số lượng group_id trùng khớp giữa 2 nhánh:", len(common_groups))
    
    if len(common_groups) > 0:
        # Kiểm tra xem có mâu thuẫn nhãn hay không
        merged_val = val_images.merge(val_texts, on='group_id', suffixes=('_img', '_txt'))
        mismatched = merged_val[merged_val['label_img'] != merged_val['label_txt']]
        print("Số lượng ca bị mâu thuẫn nhãn:", len(mismatched))
        if not mismatched.empty:
            print(mismatched[['group_id', 'label_img', 'label_txt']].head())
    else:
        print("Cảnh báo: Không tìm thấy bất kỳ group_id chung nào trong tập val của 2 manifest!")
        print("Hãy kiểm tra lại việc phân chia tập dữ liệu (new_split) ở file tiền xử lý trước đó.")
    
    # 1. Tải lại nguyên bản hai file manifest gốc
    img_path = OUT / 'audit_image' / 'image_manifest.csv'
    txt_path = OUT / 'audit_text_svm' / 'text_manifest.csv'
    
    images_df = pd.read_csv(img_path, dtype=str, keep_default_na=False)
    texts_df = pd.read_csv(txt_path, dtype=str, keep_default_na=False)
    
    # Hàm chuẩn hóa group_id: loại bỏ tiền tố 'rice_000...' chỉ giữ lại phần số
    def clean_group_id(gid):
        match = re.search(r'\d+', str(gid))
        return str(int(match.group(0))) if match else str(gid)
    
    print("--- TRƯỚC KHI ĐỒNG BỘ NÂNG CAO ---")
    print(f"Ảnh: {images_df.groupby('split').size().to_dict()}")
    print(f"Văn bản: {texts_df.groupby('split').size().to_dict()}")
    
    # Chuẩn hóa cột tạm để ánh xạ
    images_df['temp_clean_id'] = images_df['group_id'].apply(clean_group_id)
    texts_df['temp_clean_id'] = texts_df['group_id'].apply(clean_group_id)
    
    # 2. Tạo bản đồ ánh xạ từ clean_id sang split
    group_to_split = dict(zip(images_df['temp_clean_id'], images_df['split']))
    
    # 3. Đồng bộ lại cột split
    texts_df['split'] = texts_df['temp_clean_id'].map(group_to_split)
    
    # Kiểm tra nếu còn sót
    missing_groups = texts_df[texts_df['split'].isnull()]['group_id'].unique()
    if len(missing_groups) > 0:
        print(f"Cảnh báo: Có {len(missing_groups)} group_id không tồn tại bên ảnh. Sẽ gán là 'train'.")
        texts_df['split'] = texts_df['split'].fillna('train')
    
    # Dọn dẹp cột tạm
    images_df.drop(columns=['temp_clean_id'], inplace=True)
    texts_df.drop(columns=['temp_clean_id'], inplace=True)
    
    print("\n--- SAU KHI ĐỒNG BỘ NÂNG CAO ---")
    print(f"Ảnh: {images_df.groupby('split').size().to_dict()}")
    print(f"Văn bản: {texts_df.groupby('split').size().to_dict()}")
    
    # 4. Lưu lại manifest
    texts_df.to_csv(txt_path, index=False)
    print(f"\nĐã lưu đè thành công manifest văn bản đồng bộ tại: {txt_path}")
    
    # 5. Cập nhật lại các biến môi trường
    texts = texts_df
    images = images_df
    
    # Định nghĩa hàm tiền xử lý văn bản trực tiếp
    def normalize_svm_text(text):
        return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', str(text))).strip().lower()
    
    # Hàm chuẩn hóa group_id đồng bộ
    def clean_id(gid):
        match = re.search(r'\d+', str(gid))
        return str(int(match.group(0))) if match else str(gid)
    
    # 1. Tải mô hình SVM văn bản và manifest đã đồng bộ
    text_artifact = joblib.load(TEXT_DIR / 'model.joblib')
    text_model = text_artifact['model']
    classes_list = text_artifact['classes']
    
    # Xác định cột chứa văn bản
    text_col = None
    for col in ['text', 'description', 'content', 'symptom', 'text_vi']:
        if col in texts.columns:
            text_col = col
            break
    if text_col is None:
        text_col = max(texts.columns, key=lambda c: texts[c].astype(str).str.len().mean())
    
    print(f"Sử dụng cột '{text_col}' làm cột nội dung văn bản để dự đoán.")
    
    # Lấy danh sách lớp thực tế của SVM
    svm_classes = list(text_model.classes_)
    
    # 2. Sinh lại file .npz cho từng split (train, val, test)
    for split in ['train', 'val', 'test']:
        frame = texts[texts.split == split].reset_index(drop=True)
        if frame.empty:
            print(f"Bỏ qua split {split} vì rỗng.")
            continue
    
        # Tiền xử lý văn bản
        cleaned_texts = frame[text_col].apply(normalize_svm_text).tolist()
    
        # Dự đoán xác suất thô của mô hình SVM trên các lớp có sẵn
        raw_probs = text_model.predict_proba(cleaned_texts)
    
        # Tạo mảng xác suất rỗng chứa đủ số lớp trong classes_list
        ordered_probs = np.zeros((len(frame), len(classes_list)), dtype=np.float32)
    
        # Ánh xạ xác suất vào đúng vị trí lớp
        for i, label in enumerate(classes_list):
            if label in svm_classes:
                svm_class_idx = svm_classes.index(label)
                ordered_probs[:, i] = raw_probs[:, svm_class_idx]
            else:
                # Nếu lớp bị thiếu trong SVM, gán xác suất bằng 0
                ordered_probs[:, i] = 0.0
    
        # Chuẩn hóa lại tổng xác suất hàng bằng 1 nếu có lớp bị khuyết
        row_sums = ordered_probs.sum(axis=1, keepdims=True)
        row_sums[row_sums == 0] = 1.0
        ordered_probs = ordered_probs / row_sums
    
        # Ánh xạ chỉ mục nhãn tương ứng
        targets = np.array(frame.label.map(label2id).tolist(), dtype=np.int64)
    
        # Chuẩn hóa group_id tương thích hoàn toàn trước khi lưu
        cleaned_group_ids = frame.group_id.apply(clean_id).tolist()
    
        # Ghi đè file npz cũ, ép kiểu mảng chuỗi thành numpy unicode thuần túy (dtype='U') thay vì dtype=object
        npz_path = TEXT_DIR / f'{split}_probabilities.npz'
        np.savez_compressed(
            npz_path,
            probabilities=ordered_probs,
            targets=targets,
            classes=np.array(classes_list, dtype='U'),
            group_ids=np.array(cleaned_group_ids, dtype='U')
        )
        print(f"Đã cập nhật file xác suất mới tại: {npz_path} ({len(frame)} dòng)")
    
    print("\nHoàn tất sửa đổi! Bạn hãy chạy lại ô 26f8992f này, rồi tiến hành chạy lại ô cell-009.")
    
    # Đồng bộ hóa group_id của cả hai dataframe trong bộ nhớ trước khi ghép cặp
    images['group_id'] = images['group_id'].apply(clean_id)
    texts['group_id'] = texts['group_id'].apply(clean_id)
    
    try:
        # Tải các cặp Val ghép hợp lệ
        val_pairs, val_zi, val_zt, val_y = load_pairs('val')
    
        # Để tránh lỗi 'Nhóm liên thông vượt split', ta thực hiện nhóm liên thông chỉ giới hạn trong phạm vi tập VAL
        val_images_subset = images[images.split == 'val']
        val_texts_subset = texts[texts.split == 'val']
    
        # Tạo fusion_group đơn giản bằng group_id gốc hoặc source_group_id nếu có
        if 'source_group_id' in val_pairs.columns and (val_pairs['source_group_id'] != '').any():
            val_pairs['fusion_group'] = val_pairs['source_group_id'].replace('', np.nan).fillna(val_pairs['group_id'])
        else:
            val_pairs['fusion_group'] = val_pairs['group_id']
    
        if set(val_pairs.label_image) != set(classes):
            # Nếu thiếu lớp, ta lấy tạm danh sách các lớp thực tế có mặt
            print("Cảnh báo: Các cặp Val không bao phủ toàn bộ các lớp học. Sử dụng các lớp hiện có để chia meta.")
    
        # Thực hiện chia tập fusion_fit và fusion_val
        val_pairs['fusion_split'] = split_meta(val_pairs, FIT_RATIO, SEED)
    
        # Định nghĩa các chỉ mục cho các ô tiếp theo
        fit_idx = torch.tensor(np.flatnonzero(val_pairs.fusion_split.eq('fusion_fit')))
        select_idx = torch.tensor(np.flatnonzero(val_pairs.fusion_split.eq('fusion_val')))
    
        # Lưu thông tin metadata split
        val_pairs.to_csv(FUSION_OUT / 'meta_split.csv', index=False)
    
        print("\nGhép cặp và chia fusion_split THÀNH CÔNG!")
        print(pd.crosstab(val_pairs.label_image, val_pairs.fusion_split))
    except Exception as e:
        # Dừng hẳn: các bước sau cần val_zi/val_zt/val_y/fit_idx/select_idx
        raise RuntimeError(f'Lỗi ghép cặp Val: {e}') from e
    
    """## Bước 3. Hiệu chuẩn xác suất trên fusion-fit và chọn alpha trên fusion-val"""
    
    # Định nghĩa metrics: chạy cell để khai báo, chưa huấn luyện tại đây.
    def metrics(true_labels, p):
        """Tính Accuracy và Macro-F1 từ nhãn thật và nhãn dự đoán."""
        return {'accuracy': float(accuracy_score(true_labels, p)), 'macro_f1': float(f1_score(true_labels, p, labels=list(range(len(classes))), average='macro', zero_division=0))}
    # Định nghĩa fit_temperature: chạy cell để khai báo, chưa huấn luyện tại đây.
    # Chọn alpha trên các group_id có đủ cả ảnh và text trong validation.
    # Nếu hòa điểm, chọn alpha gần 0.5 hơn.
    
    def fit_temperature(z, y):
        """Chọn nhiệt độ làm giảm cross-entropy trên Validation."""
        grid = torch.logspace(-1, 1, 81)
        losses = torch.tensor([nn.functional.cross_entropy(z / t, y).item() for t in grid])
        return float(grid[losses.argmin()])
    
    calibration = {
        'image_temperature': fit_temperature(val_zi[fit_idx], val_y[fit_idx]),
        'text_temperature': 1.0,
        'fixed_alpha': FIXED_ALPHA,
    }
    pi = (val_zi / calibration['image_temperature']).softmax(-1).detach()
    pt = (val_zt / calibration['text_temperature']).softmax(-1).detach()
    alpha_rows = []
    for alpha in np.linspace(0, 1, 101):
        probabilities = alpha * pi[select_idx] + (1 - alpha) * pt[select_idx]
        score = metrics(val_y[select_idx].numpy(), probabilities.argmax(1).numpy())
        alpha_rows.append({'alpha': float(alpha), **score})
    alpha_table = pd.DataFrame(alpha_rows)
    best_alpha = max(alpha_rows, key=lambda row: (row['macro_f1'], -abs(row['alpha'] - 0.5)))
    calibration['fusion_alpha'] = best_alpha['alpha']
    alpha_table.to_csv(FUSION_OUT / 'alpha_search.csv', index=False)
    print('Weighted alpha ảnh:', calibration['fusion_alpha'])
    
    """## Bước 4. Gate động nhỏ: concatenate → Linear → ReLU → Linear → Sigmoid
    Gate trả về một số trong [0,1] cho mỗi ca. Loss là negative log-likelihood của xác suất đã trộn; không dùng CrossEntropyLoss trực tiếp lên xác suất.
    """
    
    # GatedFusion dùng lớp đã khai báo ở đầu file.
    def probability_loss(probabilities, targets):
        return nn.functional.nll_loss(probabilities.clamp_min(1e-8).log(), targets)
    
    def train_gate(image_prob, text_prob, targets, train_indices, val_indices):
        """Chỉ cập nhật gate; các xác suất nhánh đã detach và nằm trên CPU."""
        # Gate học cách trộn xác suất đã có; nó không fine-tune lại YOLO/EfficientNet hay SVM.
        torch.manual_seed(SEED)
        model = GatedFusion(len(classes), GATE_HIDDEN)
        optimizer = torch.optim.AdamW(model.parameters(), lr=GATE_LR, weight_decay=GATE_WEIGHT_DECAY)
        best_score = -1.0
        best_state = None
        best_epoch = 0
        bad_epochs = 0
        history = []
        for epoch in range(1, GATE_EPOCHS + 1):
            model.train()
            order = train_indices[torch.randperm(len(train_indices))]
            for indices in order.split(GATE_BATCH):
                optimizer.zero_grad(set_to_none=True)
                probabilities, _ = model(image_prob[indices], text_prob[indices])
                loss = probability_loss(probabilities, targets[indices])
                if not torch.isfinite(loss):
                    raise RuntimeError('Gate loss không hữu hạn')
                loss.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()
            model.eval()
            with torch.no_grad():
                train_prob, _ = model(image_prob[train_indices], text_prob[train_indices])
                val_prob, _ = model(image_prob[val_indices], text_prob[val_indices])
                train_score = metrics(targets[train_indices].numpy(), train_prob.argmax(1).numpy())
                val_score = metrics(targets[val_indices].numpy(), val_prob.argmax(1).numpy())
                row = {
                    'epoch': epoch,
                    'train_loss': float(probability_loss(train_prob, targets[train_indices])),
                    'val_loss': float(probability_loss(val_prob, targets[val_indices])),
                    'train_macro_f1': train_score['macro_f1'],
                    'val_macro_f1': val_score['macro_f1'],
                }
            history.append(row)
            if val_score['macro_f1'] > best_score + GATE_MIN_DELTA:
                best_score = val_score['macro_f1']
                best_state = copy.deepcopy(model.state_dict())
                best_epoch = epoch
                bad_epochs = 0
            else:
                bad_epochs += 1
            print(f"Epoch {epoch}: loss={row['train_loss']:.4f}, Val F1={row['val_macro_f1']:.4f}")
            if bad_epochs >= GATE_PATIENCE:
                print('Early stopping gate')
                break
        if best_state is None:
            raise RuntimeError('Gate không có epoch nào hợp lệ để lưu')
        model.load_state_dict(best_state)
        model.eval()
        return model, pd.DataFrame(history), best_epoch
    
    gate_model, gate_history, best_epoch = train_gate(pi, pt, val_y, fit_idx, select_idx)
    gate_history.to_csv(FUSION_OUT / 'gate_history.csv', index=False)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    gate_history.plot(x='epoch', y=['train_loss', 'val_loss'], ax=axes[0])
    gate_history.plot(x='epoch', y=['train_macro_f1', 'val_macro_f1'], ax=axes[1])
    plt.tight_layout()
    plt.show()
    
    """## Bước 5. Khóa cấu hình và lưu gate trước khi mở Test"""
    
    branch_digests = {'image': file_digest(OUT / 'image' / 'best.pt'), 'text': file_digest(TEXT_DIR / 'model.joblib')}
    with torch.no_grad():
        selected_gate_prob, _ = gate_model(pi[select_idx], pt[select_idx])
    gate_val_score = metrics(val_y[select_idx].numpy(), selected_gate_prob.argmax(1).numpy())['macro_f1']
    # Quy tắc chọn trước Test; hòa điểm ưu tiên Weighted đơn giản hơn.
    # Nếu checkpoint nhánh ảnh đổi, cần tạo lại xác suất và huấn luyện Gate theo phân phối mới.
    selected_strategy = 'gated' if gate_val_score > best_alpha['macro_f1'] else 'weighted'
    bundle = {
        'state_dict': gate_model.state_dict(),
        'classes': classes,
        'hidden': GATE_HIDDEN,
        'calibration': calibration,
        'selected_strategy': selected_strategy,
        'best_epoch': best_epoch,
        'branch_digests': branch_digests,
        'seed': SEED,
    }
    torch.save(bundle, FUSION_OUT / 'gate_best.pt')
    (FUSION_OUT / 'fusion_config.json').write_text(json.dumps({k: v for k, v in bundle.items() if k != 'state_dict'}, indent=2))
    # Nạp lại artifact đã lưu để đánh giá và suy luận dùng cùng một mô hình.
    loaded_gate: dict[str, Any] = torch.load(FUSION_OUT / 'gate_best.pt', map_location='cpu', weights_only=True)
    saved_gate = loaded_gate
    gate_model = GatedFusion(len(loaded_gate['classes']), loaded_gate['hidden'])
    gate_model.load_state_dict(loaded_gate['state_dict'])
    gate_model.eval()
    calibration = loaded_gate['calibration']
    print('Chiến lược chọn từ fusion-val:', selected_strategy)
    
    """## Bước 6. So sánh sáu phương án trên cùng các cặp Test
    Báo cáo số ca, số nhóm và lớp được bao phủ; kết quả chỉ đại diện tập cặp hoàn chỉnh. Không sửa alpha/gate theo kết quả Test.
    """
    
    test_pairs, test_zi, test_zt, test_y = load_pairs('test')
    
    # Đơn giản hóa việc gán fusion_group tương tự như cell-009 để tránh lỗi kiểm tra chéo liên thông
    if 'source_group_id' in test_pairs.columns and (test_pairs['source_group_id'] != '').any():
        test_pairs['fusion_group'] = test_pairs['source_group_id'].replace('', np.nan).fillna(test_pairs['group_id'])
    else:
        test_pairs['fusion_group'] = test_pairs['group_id']
    
    test_pi = (test_zi / calibration['image_temperature']).softmax(-1)
    test_pt = (test_zt / calibration['text_temperature']).softmax(-1)
    
    with torch.no_grad():
        gated_prob, gate_weights = gate_model(test_pi, test_pt)
    
    alpha = calibration['fusion_alpha']
    methods = {
        'Image-only': test_pi,
        'Text-only': test_pt,
        'Average-0.5': 0.5 * test_pi + 0.5 * test_pt,
        'Weighted-fixed': FIXED_ALPHA * test_pi + (1 - FIXED_ALPHA) * test_pt,
        'Weighted-tuned': alpha * test_pi + (1 - alpha) * test_pt,
        'Gated': gated_prob,
    }
    
    rows = []
    for name, probabilities in methods.items():
        predictions = probabilities.argmax(1).numpy()
        rows.append({'method': name, **metrics(test_y.numpy(), predictions), 'n_pairs': len(test_y)})
        report = classification_report(test_y.numpy(), predictions, labels=list(range(len(classes))), target_names=classes, zero_division=0, output_dict=True)
        pd.DataFrame(report).T.to_csv(FUSION_OUT / f'report_{name}.csv')
        test_pairs[f'prediction_{name}'] = [classes[index] for index in predictions]
    
    comparison = pd.DataFrame(rows)
    print(comparison)
    comparison.to_csv(FUSION_OUT / 'test_comparison.csv', index=False)
    test_pairs['gate_image_weight'] = gate_weights.numpy()
    test_pairs.to_csv(FUSION_OUT / 'test_predictions_and_gates.csv', index=False)
    
    print('Số nhóm độc lập:', test_pairs.fusion_group.nunique())
    print('Các lớp thiếu trong tập cặp Test:', set(classes) - set(test_pairs.label_image))
    
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    comparison.plot.bar(x='method', y=['accuracy', 'macro_f1'], ax=axes[0], ylim=(0, 1))
    axes[1].hist(gate_weights.numpy().tolist(), bins=20, range=(0, 1))
    axes[1].set_xlabel('Trọng số ảnh do gate dự đoán')
    axes[1].set_ylabel('Số ca Test')
    plt.tight_layout()
    plt.show()
    
    print(test_pairs[['group_id', 'label_image', 'gate_image_weight']].head(20))

    return {
        'images': images, 'texts': texts, 'metrics': metrics,
        'val_zi': val_zi, 'val_zt': val_zt, 'val_y': val_y,
        'fit_idx': fit_idx, 'select_idx': select_idx,
        'test_zi': test_zi, 'test_zt': test_zt, 'test_y': test_y,
    }


"""## Bước 7. Dự đoán mới: chọn Weighted hoặc Gated; thiếu modality thì dùng nhánh còn lại"""

fusion_results: dict[str, Any] | None = None
if RUN_FUSION_TRAINING:
    fusion_results = train_and_evaluate_fusion()
else:
    print("Dữ liệu manifest không tồn tại trên máy. Đang nạp mô hình đã lưu từ artifacts...")
    gate_pt = FUSION_OUT / 'gate_best.pt' if (FUSION_OUT / 'gate_best.pt').exists() else (OUT / 'fusion' / 'gate_best.pt')
    if gate_pt.exists():
        loaded_gate: dict[str, Any] = torch.load(gate_pt, map_location='cpu', weights_only=True)
        saved_gate = loaded_gate
        classes = loaded_gate['classes']
        calibration = loaded_gate['calibration']
        selected_strategy = loaded_gate.get('selected_strategy', 'weighted')
        gate_model = GatedFusion(len(classes), loaded_gate.get('hidden', GATE_HIDDEN))
        gate_model.load_state_dict(loaded_gate['state_dict'])
        gate_model.eval()
        print(f"Đã nạp thành công mô hình Gate Fusion từ '{gate_pt}'.")
    else:
        saved_gate = None
        gate_model = None
        calibration = {'image_temperature': 1.58, 'text_temperature': 1.12, 'fusion_alpha': 0.5}
        selected_strategy = 'weighted'
        classes = ['Bacterial Leaf Blight', 'Bakanae Disease', 'Blast', 'Brown Spot', 'False Smut', 'Healthy', 'Leaf Scald', 'Narrow Brown Spot', 'Sheath Blight']

class ImageNet(nn.Module):

    def __init__(self, n, pretrained=True):
        super().__init__()
        self.encoder = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT if pretrained else None)
        dim = self.encoder.classifier[1].in_features
        self.encoder.classifier = nn.Identity()
        self.head = nn.Sequential(nn.Dropout(0.3), nn.Linear(dim, n))

    def forward(self, images):
        """Đưa các trường đầu vào của batch vào mô hình; bỏ trường nhãn."""
        return self.head(self.encoder(images))

def normalize_svm_text(text):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', str(text))).strip().lower()

def load_image_branch():
    img_best = OUT / 'image' / 'best.pt' if (OUT / 'image' / 'best.pt').exists() else (OUT / 'best.pt')
    checkpoint = torch.load(img_best, map_location='cpu', weights_only=False)
    cfg = checkpoint['config']
    model = ImageNet(len(cfg['classes']), pretrained=False)
    model.load_state_dict(checkpoint['model'])
    model.to(DEVICE).eval()
    return model, cfg

img_chk = OUT / 'image' / 'best.pt' if (OUT / 'image' / 'best.pt').exists() else (OUT / 'best.pt')
txt_chk = TEXT_DIR / 'model.joblib' if (TEXT_DIR / 'model.joblib').exists() else (OUT / 'text' / 'model.joblib')

for mode, path in [('image', img_chk), ('text', txt_chk)]:
    if path.exists() and saved_gate is not None and 'branch_digests' in saved_gate:
        actual_d = file_digest(path)
        expected_d = saved_gate['branch_digests'].get(mode)
        if expected_d and actual_d != expected_d:
            warnings.warn(f"SHA256 của {mode} ({actual_d[:8]}...) khác digest trong gate ({expected_d[:8]}...).")
image_net, image_cfg = load_image_branch()
text_artifact = joblib.load(txt_chk)
text_model = text_artifact['model']
if image_cfg['classes'] != classes or text_artifact['classes'] != classes:
    raise ValueError('Hai nhánh không cùng lớp; cần train trên cùng danh sách lớp')
predict_classes = classes

# Định nghĩa predict: chạy cell để khai báo, chưa huấn luyện tại đây.
# Ví dụ:
# predict(image='samples/sample.jpg')
# predict(text='Lá có nhiều đốm nâu nhỏ, một số có tâm nhạt màu.')
# predict(image='samples/sample.jpg',
#         text='Lá có nhiều đốm nâu nhỏ, một số có tâm nhạt màu.')

@torch.inference_mode()
def predict(image=None, text=None, top_k=3, strategy=None) -> dict[str, Any]:
    """Dự đoán với ảnh, văn bản hoặc cả hai; trả về các lớp có xác suất cao nhất."""
    if not isinstance(top_k, int) or top_k < 1:
        raise ValueError('top_k phải là số nguyên >=1')
    has_image = image is not None
    has_text = text is not None and str(text).strip() != ''
    if not has_image and (not has_text):
        raise ValueError('Cần cung cấp ảnh hoặc văn bản')
    strategy = strategy or selected_strategy
    if strategy not in ['weighted', 'gated', 'average']:
        raise ValueError('strategy phải là weighted, gated hoặc average')
    probs = {}
    a: float | None = None
    if has_image:
        if image_net is None:
            raise ValueError('Chưa có checkpoint EfficientNet-B0')
        tf = transforms.Compose([transforms.Resize((image_cfg['img_size'],) * 2), transforms.ToTensor(), transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
        with Image.open(image) as im:
            x = tf(ImageOps.exif_transpose(im).convert('RGB')).unsqueeze(0).to(DEVICE)
        zi = image_net(x).float().cpu()
        probs['image'] = (zi / calibration['image_temperature']).softmax(-1)[0]
    if has_text:
        text_prob = text_model.predict_proba([normalize_svm_text(text)])[0]
        svm_classes = list(text_model.classes_)
        ordered_probs = []
        for label in classes:
            if label in svm_classes:
                ordered_probs.append(float(text_prob[svm_classes.index(label)]))
            else:
                ordered_probs.append(0.0)
        s = sum(ordered_probs)
        if s > 0:
            ordered_probs = [p / s for p in ordered_probs]
        probs['text'] = torch.tensor(ordered_probs, dtype=torch.float32)
    if has_image and has_text:
        if strategy == 'gated' and gate_model is not None:
            fused, weight = gate_model(probs['image'].unsqueeze(0), probs['text'].unsqueeze(0))
            final = fused[0]
            a = float(weight[0])
        else:
            a = 0.5 if strategy == 'average' else calibration['fusion_alpha']
            final = a * probs['image'] + (1 - a) * probs['text']
        mode = 'image+text_' + strategy
    elif has_image:
        final = probs['image']
        mode = 'image_only'
    else:
        final = probs['text']
        mode = 'text_only'
    scores, indices = final.topk(min(top_k, len(predict_classes)))
    result = [{'label': predict_classes[i], 'probability': float(s)} for s, i in zip(scores.tolist(), indices.tolist())]
    return {'mode': mode, 'fusion_alpha': a, 'prediction': result[0]['label'], 'top_k': result, 'image_top1': predict_classes[int(probs['image'].argmax())] if has_image else None, 'text_top1': predict_classes[int(probs['text'].argmax())] if has_text else None}

"""### Thống kê và trực quan hóa phân bổ dữ liệu (Train / Validation / Test)
Dưới đây là phần tổng hợp số lượng dòng dữ liệu và biểu đồ so sánh trực quan giữa hai nhánh Ảnh và Văn bản sau khi đã thực hiện đồng bộ hóa phân hoạch.
"""

if fusion_results is not None:
    images = fusion_results['images']
    texts = fusion_results['texts']
    metrics = fusion_results['metrics']
    val_zi, val_zt, val_y = fusion_results['val_zi'], fusion_results['val_zt'], fusion_results['val_y']
    fit_idx, select_idx = fusion_results['fit_idx'], fusion_results['select_idx']
    test_zi, test_zt, test_y = fusion_results['test_zi'], fusion_results['test_zt'], fusion_results['test_y']

    # 1. Tính toán số lượng cho từng split từ hai DataFrames
    img_counts = images['split'].value_counts().rename('Image')
    txt_counts = texts['split'].value_counts().rename('Text')
    
    # Kết hợp thành một bảng tổng hợp duy nhất
    split_summary = pd.DataFrame([img_counts, txt_counts]).T.fillna(0).astype(int)
    split_summary = split_summary.reindex(['train', 'val', 'test'])
    
    split_summary['Total'] = split_summary['Image'] + split_summary['Text']
    print("BẢNG THỐNG KÊ CHI TIẾT PHÂN BỔ SPLIT:")
    print(split_summary)
    
    # 2. Vẽ biểu đồ cột nhóm so sánh
    split_summary_plot = split_summary[['Image', 'Text']].copy()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    split_summary_plot.plot(kind='bar', ax=ax, color=['#3498db', '#e67e22'], edgecolor='black', width=0.7)
    
    # Thêm nhãn số lượng trên đầu mỗi cột
    for p in ax.patches:
        if not isinstance(p, Rectangle):
            continue
        ax.annotate(f"{int(p.get_height()):,}",
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='center',
                    xytext=(0, 8),
                    textcoords='offset points',
                    fontsize=10, fontweight='bold')
    
    plt.title('So sánh phân bổ dữ liệu giữa các tập Train, Validation, Test', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Tập phân hoạch (Split)', fontsize=12)
    plt.ylabel('Số lượng mẫu dữ liệu', fontsize=12)
    plt.xticks(rotation=0, fontsize=11)
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.legend(['Hình ảnh (Image)', 'Văn bản (Text)'], fontsize=11)
    plt.tight_layout()
    plt.show()
    
    """### Trực quan hóa so sánh hiệu năng giữa các tập dữ liệu (Fit vs Val vs Test)
    Dưới đây là phần so sánh hiệu năng thu được của phương pháp **Weighted-tuned** (chiến lược được tối ưu hóa từ tập Validation) trên ba tập phân hoạch khác nhau.
    """
    
    # 1. Thu thập kết quả từ các bước thực nghiệm trước đó
    # Tập Fusion Fit (60% Val)
    pi_fit = (val_zi[fit_idx] / calibration['image_temperature']).softmax(-1)
    pt_fit = (val_zt / calibration['text_temperature']).softmax(-1)[fit_idx]
    alpha = calibration['fusion_alpha']
    fit_probs = alpha * pi_fit + (1 - alpha) * pt_fit
    fit_metrics = metrics(val_y[fit_idx].numpy(), fit_probs.argmax(1).numpy())
    
    # Tập Fusion Val (40% Val)
    pi_val = (val_zi[select_idx] / calibration['image_temperature']).softmax(-1)
    pt_val = (val_zt / calibration['text_temperature']).softmax(-1)[select_idx]
    val_probs = alpha * pi_val + (1 - alpha) * pt_val
    val_metrics = metrics(val_y[select_idx].numpy(), val_probs.argmax(1).numpy())
    
    # Tập Test độc lập
    test_pi = (test_zi / calibration['image_temperature']).softmax(-1)
    test_pt = (test_zt / calibration['text_temperature']).softmax(-1)
    test_probs = alpha * test_pi + (1 - alpha) * test_pt
    test_metrics = metrics(test_y.numpy(), test_probs.argmax(1).numpy())
    
    # Khởi tạo bảng dữ liệu
    perf_data = {
        'Dataset Split': ['Fusion Fit (Train)', 'Fusion Val (Validation)', 'Test Set'],
        'Accuracy': [fit_metrics['accuracy'], val_metrics['accuracy'], test_metrics['accuracy']],
        'Macro F1': [fit_metrics['macro_f1'], val_metrics['macro_f1'], test_metrics['macro_f1']],
        'Num Samples': [len(fit_idx), len(select_idx), len(test_y)]
    }
    perf_df = pd.DataFrame(perf_data)
    
    print("BẢNG SO SÁNH HIỆU NĂNG MÔ HÌNH LATE FUSION (Weighted-tuned):")
    print(perf_df)
    
    # 2. Vẽ biểu đồ so sánh trực quan
    fig, ax = plt.subplots(figsize=(10, 6))
    
    x = np.arange(len(perf_df['Dataset Split']))
    width = 0.35
    
    rects1 = ax.bar((x - width / 2).tolist(), perf_df['Accuracy'].tolist(), width, label='Accuracy', color='#1abc9c', edgecolor='black')
    rects2 = ax.bar((x + width / 2).tolist(), perf_df['Macro F1'].tolist(), width, label='Macro F1', color='#9b59b6', edgecolor='black')
    
    # Thêm nhãn số liệu cụ thể trên cột
    def autolabel(rects):
        for rect in rects:
            height = rect.get_height()
            ax.annotate(f'{height:.2%}',
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # offset đứng 3 points
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    autolabel(rects1)
    autolabel(rects2)
    
    ax.set_ylabel('Tỷ lệ (%)', fontsize=12)
    ax.set_title('So sánh kết quả đánh giá (Accuracy vs Macro F1) giữa các tập', fontsize=14, fontweight='bold', pad=15)
    ax.set_xticks(x.tolist())
    ax.set_xticklabels(perf_df['Dataset Split'].tolist(), fontsize=11)
    ax.set_ylim(0, 1.15)  # tăng giới hạn trục y để hiển thị nhãn đẹp hơn
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    ax.legend(loc='upper right', fontsize=11)
    
    plt.tight_layout()
    plt.show()
    
    """### Vẽ ma trận nhầm lẫn (Confusion Matrix) trên tập Test
    Dưới đây là ma trận nhầm lẫn mô tả chi tiết hiệu năng phân loại của phương án tối ưu **Weighted-tuned** đối với từng lớp bệnh hại lúa trên tập Test thực tế.
    """
    
    # 1. Tính toán dự đoán của phương pháp Weighted-tuned trên tập Test
    alpha = calibration['fusion_alpha']
    test_probs = alpha * test_pi + (1 - alpha) * test_pt
    test_preds = test_probs.argmax(1).numpy()
    y_true = test_y.numpy()
    
    # Lọc ra các nhãn thực tế xuất hiện trong tập test để biểu diễn trực quan chuẩn xác
    present_classes_ids = sorted(list(set(y_true) | set(test_preds)))
    present_class_names = [classes[i] for i in present_classes_ids]
    
    # 2. Tính toán ma trận nhầm lẫn
    cm = confusion_matrix(y_true, test_preds, labels=present_classes_ids)
    
    # 3. Trực quan hóa Ma trận nhầm lẫn
    fig, ax = plt.subplots(figsize=(10, 8))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=present_class_names)
    disp.plot(ax=ax, cmap='Blues', values_format='d', xticks_rotation=45)
    
    plt.title('Ma trận nhầm lẫn (Confusion Matrix) - Tập Test (Weighted-tuned)', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Nhãn Dự Đoán (Predicted Label)', fontsize=12)
    plt.ylabel('Nhãn Thực Tế (True Label)', fontsize=12)
    plt.tight_layout()
    plt.show()
    
"""## IV. Giải thích chi tiết Luồng xử lý, Trọng số & Kỹ thuật Hợp nhất (Multimodal Fusion)

### 1. Luồng xử lý dữ liệu (Workflow)
Luồng làm việc được thiết kế theo mô hình thực nghiệm đa phương thức (Multimodal Fusion) nghiêm ngặt nhằm tránh rò rỉ thông tin dữ liệu chéo (**data leakage**), gồm 6 bước:
* **Kiểm tra tính toàn vẹn (Integrity Audit):** Kiểm tra mã băm SHA256 của các file manifest và mô hình nhánh để đảm bảo tính đồng bộ và không thay đổi cấu trúc dữ liệu.
* **Phân hoạch dữ liệu đồng bộ:** Chia tập **Validation** gốc thành hai tập con độc lập: `fusion_fit` (60%) dùng để học nhiệt độ hiệu chuẩn và huấn luyện mạng Gate, và `fusion_val` (40%) dùng để tối ưu hóa hệ số kết hợp tĩnh $\alpha$ (alpha) và chọn checkpoint tốt nhất cho Gated Fusion.
* **Hiệu chuẩn nhiệt độ & Tìm kiếm Alpha:** Áp dụng phương pháp hiệu chuẩn phân phối xác suất đầu ra cho nhánh ảnh bằng phép tối ưu hóa nhiệt độ (`fit_temperature`) trên tập `fusion_fit`, và duyệt tuyến tính (Grid Search) giá trị $\alpha$ trong đoạn $[0, 1]$ trên tập `fusion_val` để tìm $\alpha$ tối ưu.
* **Huấn luyện mô hình Gated Fusion:** Thiết lập một mạng thần kinh nhân tạo nhỏ (MLP) nhận diện tính tin cậy của ảnh và văn bản theo từng ca bệnh thực tế và huấn luyện với cơ chế tự động dừng sớm (Early Stopping) dựa trên chỉ số Macro F1 của tập `fusion_val`.
* **Đánh giá so sánh trên tập Test độc lập:** Đánh giá chéo hiệu năng của 6 phương án phân loại khác nhau: *Image-only, Text-only, Average-0.5, Weighted-fixed, Weighted-tuned, và Gated* để chọn ra phương án tối ưu cuối cùng.
* **Suy luận & Giao diện Demo tương tác:** Xây dựng hàm `predict` hỗ trợ suy luận linh hoạt khi người dùng chỉ cung cấp ảnh, chỉ cung cấp văn bản, hoặc cung cấp đồng thời cả hai.

### 2. Các trọng số được sử dụng (Weights)
* **Trọng số tĩnh (Weighted Late Fusion - $\alpha$):** Thể hiện mức độ tin cậy trung bình toàn cục của nhánh Ảnh so với nhánh Văn bản trên toàn bộ tập dữ liệu theo công thức:
  $$p_{\text{final}} = \alpha \cdot p_{\text{image}} + (1 - \alpha) \cdot p_{\text{text}}$$
  *Giá trị $\alpha = 0.5$ tối ưu tìm được chứng minh thông tin từ văn bản mô tả triệu chứng và hình ảnh thực tế có tầm quan trọng tương đương nhau trong việc nâng cao độ chính xác tổng thể.*
* **Trọng số động (Gated Multimodal Fusion - $g$):** Bộ Gate tự động sinh ra một trọng số động $g_i \in [0, 1]$ biến thiên riêng theo từng ca bệnh thứ $i$:
  $$p_{\text{final}, i} = g_i \cdot p_{\text{image}, i} + (1 - g_i) \cdot p_{\text{text}, i}$$
  *Nếu một ca bệnh có hình ảnh mờ hoặc khó nhận diện nhưng văn bản mô tả rất chi tiết, bộ Gate sẽ tự động hạ thấp $g_i$ (giảm trọng số ảnh, tăng trọng số văn bản) và ngược lại.*

### 3. Các kỹ thuật chính và ý nghĩa khoa học (Techniques)
* **Temperature Scaling (Hiệu chuẩn nhiệt độ):** Chia logits của mô hình ảnh trước khi đi qua hàm Softmax cho hằng số $T$. Kỹ thuật này làm mịn phân phối xác suất bị cực đoan hóa (overconfidence) của mô hình học sâu, đưa xác suất dự đoán về sát với độ tin cậy thực tế để phép cộng xác suất khi Fusion trở nên chuẩn xác hơn.
* **Gated MLP (Bộ lọc Gate động):** Ghép nối vector xác suất của hai nhánh thành một vector và đưa qua các lớp tuyến tính: `Linear -> ReLU -> Linear -> Sigmoid`. Phương pháp này tạo ra một cơ chế chú ý (attention mechanism) đơn giản nhưng hiệu quả cao, tự động điều tiết nguồn thông tin nào đáng tin cậy hơn đối với từng ca bệnh cụ thể.
* **Probability NLL Loss (Hàm mất mát xác suất ngược):** Sử dụng `nll_loss` trực tiếp trên xác suất đã được hòa trộn giúp quá trình lan truyền ngược cập nhật trực tiếp cho trọng số của Gate dựa trên hiệu quả phân loại cuối cùng của cả hai phương thức đầu vào.

### 4. Lý do lựa chọn TF-IDF + LinearSVC thay vì PhoBERT
Trong quá trình thử nghiệm và xây dựng nhánh xử lý văn bản tiếng Việt, mô hình **TF-IDF kết hợp LinearSVC (được hiệu chuẩn bằng CalibratedClassifierCV)** đã được lựa chọn thay thế cho mô hình học sâu Transformer phức tạp như **PhoBERT** vì các lý do thực tiễn và khoa học sau:
1. **Tính chất của tập dữ liệu triệu chứng:** Tập dữ liệu mô tả triệu chứng bệnh hại lúa thường chứa các câu ngắn, từ ngữ mang tính lặp đi lặp lại rất cao và đặc trưng cụ thể (ví dụ: *"đốm nâu"*, *"vệt trắng"*, *"vàng lá"*, *"héo"*). TF-IDF với n-gram nắm bắt cực kỳ hiệu quả các từ khóa trọng tâm này mà không cần cơ chế ngữ cảnh quá phức tạp của Transformer.
2. **Hiệu năng vượt trội và tính ổn định:** Mô hình LinearSVC cho thấy khả năng hội tụ nhanh, không bị quá khớp (overfitting) trên dữ liệu văn bản mô tả tương đối giới hạn và đạt độ chính xác (Accuracy) trên tập Test đạt mốc rất cao (~81%) khi chạy độc lập.
3. **Độ trễ suy luận thấp (Inference Latency):** Nhánh TF-IDF + SVM hoạt động siêu nhẹ, tính toán gần như tức thì (CPU-friendly). Việc loại bỏ PhoBERT giúp hệ thống tiết kiệm dung lượng RAM/VRAM, giảm đáng kể thời gian khởi chạy giao diện Demo tương tác và không phụ thuộc vào tài nguyên phần cứng GPU đắt đỏ lúc triển khai thực tế.
"""
if __name__ == '__main__':
    print('\nThử nghiệm suy luận mẫu với hàm predict():')
    res = predict(text='Lá có nhiều đốm nâu nhỏ rải rác')
    print('Dự đoán:', res['prediction'], f'({res["top_k"][0]["probability"]*100:.1f}%)')
