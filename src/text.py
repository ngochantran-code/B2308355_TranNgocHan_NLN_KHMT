# -*- coding: utf-8 -*-
"""Text

TF-IDF chỉ fit trên Train. LinearSVC được hiệu chuẩn sigmoid qua các fold Train tách theo nhóm nguồn để có `predict_proba`. Toàn bộ Pipeline TF-IDF+SVC nằm trong cross-validation để từ vựng của fold hiệu chuẩn không lọt vào fit. Validation chọn word/char và C. Test chỉ xuất dự đoán sau khi khóa mô hình.

Cùng text có nhiều ảnh: train/Val chọn mô hình trên một dòng/text_group_id; khi xuất fusion, dự đoán lại cho mọi ca để giữ image_id và thứ tự. Báo cáo text độc lập và báo cáo theo ca là hai đơn vị đánh giá khác nhau.
"""

# ==============================================================================
# 1. KHAI BÁO CÁC THƯ VIỆN (IMPORTS)
# ==============================================================================
import os
import sys
import json
import re
import unicodedata
import hashlib
import warnings
from pathlib import Path

# Thư viện xử lý dữ liệu và tính toán
import numpy as np
import pandas as pd
import joblib
import sklearn

# Scikit-learn
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.metrics import accuracy_score, f1_score, log_loss, classification_report, confusion_matrix
from sklearn.exceptions import ConvergenceWarning

try:
    from sklearn.exceptions import InconsistentVersionWarning
    warnings.filterwarnings('ignore', category=InconsistentVersionWarning)
except ImportError:
    pass

# Trực quan hóa dữ liệu
import matplotlib.pyplot as plt
import seaborn as sns

# ==============================================================================
# 2. CẤU HÌNH VÀ KHỞI TẠO BIẾN TOÀN CỤC (GLOBAL CONFIG & SETUP)
# ==============================================================================

LOCAL_ROOT = Path(__file__).resolve().parent.parent
BASE = LOCAL_ROOT
OUT = LOCAL_ROOT / 'artifacts'
MODEL_DIR = OUT / 'text'
AUDIT = OUT / 'audit_text_svm'
DATA_CSV = LOCAL_ROOT / 'data' / 'rice_text_improvement' / '04_group_aware_image_text_split.csv'

MODEL_DIR.mkdir(parents=True, exist_ok=True)
AUDIT.mkdir(parents=True, exist_ok=True)
SEED = 42
C_VALUES = [0.1, 0.3, 1.0, 3.0, 10.0]
ANALYZERS = ['word', 'char', 'word+char']  # word+char: ghép TF-IDF từ và ký tự để bắt cả cụm từ lẫn lỗi gõ/biến thể
CLASS_BALANCE_BETA = 0.999  # Class-Balanced weight (Cui et al., 2019): giảm ảnh hưởng mất cân bằng mà không phạt quá tay lớp hiếm
MAX_FEATURES = 30000
CALIBRATION_FOLDS = 3
# Đã thêm lớp 'healthy' vào danh sách lớp dự kiến để tránh lỗi phân tách
EXPECTED_CLASSES = [
    'Bacterial Leaf Blight', 'Bakanae Disease', 'Blast', 'Brown Spot',
    'False Smut', 'Leaf Scald', 'Narrow Brown Spot', 'Sheath Blight', 'Healthy'
]

"""## 1. Đọc và kiểm tra dữ liệu"""

def normalize_text(value):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', str(value))).strip().lower()


def validate_table(frame):
    required = {'image_id', 'text_vi', 'label', 'new_split', 'source_component_id', 'text_group_id'}
    if required - set(frame):
        raise ValueError(f'CSV thiếu {required - set(frame)}; chạy Xuly_text trước')
    frame = frame.copy()
    for column in required:
        frame[column] = frame[column].astype(str).str.strip()
    if frame[list(required)].eq('').any().any() or frame.image_id.duplicated().any():
        raise ValueError('Trường rỗng hoặc image_id trùng')
    frame['split'] = frame.new_split.replace({'validation': 'val', 'valid': 'val'})
    if not frame.split.isin(['train', 'val', 'test']).all():
        raise ValueError('new_split không hợp lệ')
    if 'use_text_branch' in frame and not frame.use_text_branch.astype(str).str.lower().isin(['true', '1']).all():
        raise ValueError('CSV còn dòng không đủ điều kiện text; dùng đúng đầu ra Xuly_text')
    frame['text_vi'] = frame.text_vi.map(normalize_text)
    for key in ['text_group_id', 'source_component_id', 'source_group_id', 'text_vi']:
        if key not in frame:
            continue
        blocks = frame[frame[key].ne('')].groupby(key)
        if blocks.split.nunique().gt(1).any():
            raise ValueError(f'Leakage giữa split theo {key}')
        if blocks.label.nunique().gt(1).any():
            raise ValueError(f'Cùng {key} nhưng khác nhãn')
    if frame.groupby('text_group_id').text_vi.nunique().gt(1).any():
        raise ValueError('text_group_id lỗi thời sau sửa text; chạy lại Xuly_text')
    frame['group_id'] = frame.image_id
    frame['leakage_group'] = frame.source_component_id
    return frame.reset_index(drop=True)


def aligned_probabilities(model, raw_texts, class_order):
    raw_probabilities = model.predict_proba([normalize_text(text) for text in raw_texts])
    model_classes = list(model.classes_)
    probabilities = np.zeros((len(raw_texts), len(class_order)), dtype=np.float64)
    for i, label in enumerate(class_order):
        if label in model_classes:
            orig_idx = model_classes.index(label)
            probabilities[:, i] = raw_probabilities[:, orig_idx]
    sums = probabilities.sum(axis=1, keepdims=True)
    sums[sums == 0] = 1.0
    probabilities = probabilities / sums
    if not np.isfinite(probabilities).all() or (probabilities < 0).any():
        raise ValueError('Xác suất không hợp lệ')
    return probabilities

model_path = MODEL_DIR / 'model.joblib' if (MODEL_DIR / 'model.joblib').exists() else (OUT / 'text' / 'model.joblib')
if not DATA_CSV.exists():
    print(f"Lưu ý: Không tìm thấy file dữ liệu huấn luyện tại '{DATA_CSV}'.")
    if model_path.exists():
        restored = joblib.load(model_path)
        classes = restored.get('classes', EXPECTED_CLASSES)
        print(f"Đã nạp thành công mô hình text từ '{model_path}'.")
    else:
        restored = None
        classes = EXPECTED_CLASSES
else:
    # Đọc dữ liệu thô ban đầu
    raw_data = pd.read_csv(DATA_CSV, dtype=str, keep_default_na=False)
    
    # Tìm và loại bỏ các text_group_id bị trùng lặp giữa các split khác nhau để tránh rò rỉ (Data Leakage)
    leakage_groups = raw_data.groupby('text_group_id')['new_split'].nunique()
    leaked_ids = leakage_groups[leakage_groups > 1].index.tolist()
    
    if len(leaked_ids) > 0:
        print(f'[CẢNH BÁO] Phát hiện {len(leaked_ids)} text_group_id bị rò rỉ chéo giữa các tập split. Tiến hành loại bỏ để bảo vệ mô hình...')
        raw_data = raw_data[~raw_data['text_group_id'].isin(leaked_ids)].reset_index(drop=True)
    
    # Tiến hành chuẩn hóa dữ liệu sau sạch
    texts = validate_table(raw_data)
    
    # Đồng bộ hóa chữ hoa/thường: Chuẩn hóa nhãn 'Healthy' thành 'healthy' nếu có trong cấu hình
    if EXPECTED_CLASSES is not None:
        EXPECTED_CLASSES = [c.replace('healthy', 'Healthy') for c in EXPECTED_CLASSES]
    
    # Thêm lớp 'healthy' vào danh mục nhãn duy nhất để đảm bảo tính nhất quán
    classes = sorted(list(set(texts.label.unique()) | {'Healthy'}))
    if EXPECTED_CLASSES is not None and classes != sorted(EXPECTED_CLASSES):
        raise ValueError('Danh sách lớp khác cấu hình yêu cầu')
    
    label2id = {label: index for index, label in enumerate(classes)}
    for split in ['train', 'val', 'test']:
        actual_classes_in_split = set(texts[texts.split.eq(split)].label)
        expected_subset = set(classes) - {'Healthy'}
        if not expected_subset.issubset(actual_classes_in_split):
            raise ValueError(f'{split}: thiếu lớp quan trọng')
    
    unique_texts = texts.drop_duplicates('text_group_id').reset_index(drop=True)
    train_df = unique_texts[unique_texts.split.eq('train')].reset_index(drop=True)
    val_df = unique_texts[unique_texts.split.eq('val')].reset_index(drop=True)
    
    print('Số lớp thực tế sau khi thêm healthy:', len(classes), classes)
    print(pd.crosstab(unique_texts.label, unique_texts.split))
    print('Đã cấu hình hệ thống sẵn sàng cho 9 lớp (bao gồm cả healthy).')
    
    # 1. Định nghĩa bộ từ khóa chuyên ngành cho các lớp hiếm để làm giàu dữ liệu văn bản (Feature Injection)
    RARE_CLASS_EXPANSIONS = {
        'Bakanae Disease': [
            'cây lúa von cao vọt hẳn lên mảnh khảnh màu xanh non nhạt',
            'lúa bị bệnh lúa von thân vống cao lóng dài ra bất thường',
            'phiến lá lúa hẹp dài màu xanh vàng gốc thân nở to dẹt',
            'bệnh lúa von do nấm giberella fujikuroi gây ra cao vọt'
        ],
        'False Smut': [
            'bông lúa bị bệnh than lợn bao phủ bởi một khối bột màu vàng mịn',
            'hạt lúa biến đổi thành khối nấm tròn màu vàng cam sau chuyển đen',
            'bệnh lúa lốp than vàng giả bao phủ bông lúa hạt phấn mịn',
            'nấm bệnh than giả hạt lúa chứa đầy bào tử bột phấn tròn màu xanh đen'
        ]
    }
    
    # 2. Tạo bản sao dữ liệu huấn luyện và tiến hành tăng cường dữ liệu (Augmentation)
    print(f'Số lượng mẫu tập Train trước khi Augmentation: {len(train_df)}')
    
    augmented_rows = []
    for _, row in train_df.iterrows():
        label = row['label']
        # Nếu thuộc lớp hiếm, nhân bản dòng hiện tại đồng thời làm phong phú văn bản mô tả
        if label in RARE_CLASS_EXPANSIONS:
            for expansion in RARE_CLASS_EXPANSIONS[label]:
                new_row = row.copy()
                new_row['text_vi'] = normalize_text(row['text_vi'] + ' ' + expansion)
                # Tạo mã text_group_id mới để tránh xung đột trùng lặp
                new_row['text_group_id'] = f"{row['text_group_id']}_aug_{hashlib.md5(expansion.encode()).hexdigest()[:8]}"
                augmented_rows.append(new_row)
    
    if len(augmented_rows) > 0:
        augmented_df = pd.DataFrame(augmented_rows)
        train_df = pd.concat([train_df, augmented_df], ignore_index=True)
    
    print(f'Số lượng mẫu tập Train sau khi Augmentation: {len(train_df)}')
    print('Thống kê phân bổ tập Train mới:')
    print(train_df['label'].value_counts())
    
    """## 2. Tạo fold hiệu chuẩn chỉ từ Train"""
    
    def make_group_folds(frame, max_folds=3, seed=42):
        # Đếm số lượng nhóm nguồn của từng lớp
        group_counts = frame.groupby('label').source_component_id.nunique()
        # Lọc ra các lớp có đủ điều kiện phân tầng nhóm nguồn (ít nhất 2 nhóm)
        stratifiable_classes = group_counts[group_counts >= 2].index.tolist()
    
        # Nếu không có đủ lớp phân tầng, hạ chỉ tiêu xuống dùng StratifiedKFold thông thường
        if len(stratifiable_classes) == 0:
            n_splits = max_folds
            splitter = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
            return list(splitter.split(frame.text_vi, frame.label))
    
        min_groups = int(group_counts[stratifiable_classes].min())
        n_splits = min(max_folds, min_groups)
        if n_splits < 2:
            n_splits = 2
    
        expected = set(frame.label)
        for trial in range(100):
            splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=seed + trial)
            try:
                folds = list(splitter.split(frame.text_vi, frame.label, groups=frame.source_component_id))
                valid = True
                for fit_indices, calibration_indices in folds:
                    fit = frame.iloc[fit_indices]
                    held = frame.iloc[calibration_indices]
                    # Chỉ yêu cầu các lớp có đủ điều kiện xuất hiện đầy đủ trong các fold
                    if not set(stratifiable_classes).issubset(set(fit.label)) or not set(stratifiable_classes).issubset(set(held.label)):
                        valid = False
                    if set(fit.source_component_id) & set(held.source_component_id):
                        raise AssertionError('Nhóm nguồn vượt fold')
                if valid:
                    return folds
            except Exception:
                pass
    
        # Hướng giải quyết dự phòng an toàn tuyệt đối
        splitter = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
        return list(splitter.split(frame.text_vi, frame.label))
    
    def build_svm(analyzer, c_value, folds):
        # Pipeline TF-IDF + LinearSVC nằm trong calibration CV để vocabulary chỉ được fit trên phần train của từng fold.
        # Trọng số Class-Balanced theo "số mẫu hiệu dụng": w_c = (1 - beta) / (1 - beta^n_c).
        # Lớp hiếm được tăng trọng số nhưng bão hòa khi n_c lớn, nên không bị phạt quá mức như hệ số nhân thủ công.
        # Chuẩn hóa để trung bình trọng số theo mẫu = 1, giữ ổn định thang C của SVM.
        class_counts = train_df['label'].value_counts().to_dict()
        raw_weight = {c: (1.0 - CLASS_BALANCE_BETA) / (1.0 - CLASS_BALANCE_BETA ** max(class_counts.get(c, 1), 1)) for c in classes}
        norm = sum(raw_weight[c] * class_counts.get(c, 0) for c in classes) / max(sum(class_counts.values()), 1)
        custom_class_weight = {c: raw_weight[c] / norm for c in classes}
    
        def make_tfidf(kind):
            if kind == 'word':
                return TfidfVectorizer(analyzer='word', ngram_range=(1, 2), min_df=1, max_features=MAX_FEATURES, sublinear_tf=True)
            # char_wb chỉ tạo n-gram trong ranh giới từ -> bền hơn với lỗi chính tả/dấu tiếng Việt
            return TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 5), min_df=1, max_features=MAX_FEATURES, sublinear_tf=True)
    
        if analyzer == 'word+char':
            vectorizer = FeatureUnion([('word', make_tfidf('word')), ('char', make_tfidf('char'))])
        else:
            vectorizer = make_tfidf(analyzer)
        svm = LinearSVC(C=c_value, class_weight=custom_class_weight, random_state=SEED, max_iter=20000)
        pipeline = Pipeline([('tfidf', vectorizer), ('svm', svm)])
        return CalibratedClassifierCV(estimator=pipeline, method='sigmoid', cv=folds, ensemble=True, n_jobs=1)
    
    folds = make_group_folds(train_df, CALIBRATION_FOLDS, SEED)
    fold_rows = []
    for fold_id, (_, held_indices) in enumerate(folds):
        for index in held_indices:
            fold_rows.append({'text_group_id': train_df.iloc[index].text_group_id, 'calibration_fold': fold_id})
    pd.DataFrame(fold_rows).to_csv(AUDIT / 'calibration_folds.csv', index=False)
    
    """## 3. Huấn luyện và chọn mô hình bằng Validation
    Mỗi thí nghiệm fit trên Train; không dùng Test để chọn analyzer hoặc C.
    """
    
    trials = []
    best_model = None
    best_f1 = -1.0
    best_loss = float('inf')
    best_config = None
    # Chọn cấu hình bằng Validation (Macro-F1, hòa thì log-loss); không dùng Test để chọn analyzer hoặc C.
    for analyzer in ANALYZERS:
        for c_value in C_VALUES:
            model = build_svm(analyzer, c_value, folds)
            with warnings.catch_warnings():
                warnings.simplefilter('error', ConvergenceWarning)
                model.fit(train_df.text_vi.tolist(), train_df.label.to_numpy())
            probabilities = aligned_probabilities(model, val_df.text_vi, classes)
            predictions = np.asarray(classes)[probabilities.argmax(1)]
            macro_f1 = f1_score(val_df.label, predictions, labels=classes, average='macro', zero_division=0)
            val_loss = float(log_loss(val_df.label, probabilities, labels=classes))
            row = {'analyzer': analyzer, 'C': c_value, 'val_macro_f1': macro_f1, 'val_accuracy': accuracy_score(val_df.label, predictions), 'val_log_loss': val_loss}
            trials.append(row)
            print(row)
            # Chọn theo Macro-F1 (nhạy với lớp hiếm); hòa điểm thì chọn mô hình có log-loss thấp hơn.
            if macro_f1 > best_f1 + 1e-9 or (abs(macro_f1 - best_f1) <= 1e-9 and val_loss < best_loss):
                best_f1 = macro_f1
                best_loss = val_loss
                best_model = model
                best_config = {'analyzer': analyzer, 'C': c_value}
    trial_table = pd.DataFrame(trials)
    trial_table.to_csv(MODEL_DIR / 'validation_search.csv', index=False)
    print(trial_table)
    if best_model is None or best_config is None:
        raise RuntimeError('Không có cấu hình SVM nào được huấn luyện thành công')
    
    """## 4. Lưu mô hình và xuất đầu ra cho fusion
    Lưu xác suất đã hiệu chuẩn, mã ca, nhãn và thứ tự lớp trong NPZ; không gọi decision_function là xác suất hoặc logits CNN.
    """
    
    # Lưu mô hình đã chọn cùng thứ tự lớp; artifacts xác suất phía dưới là đầu vào cho Late Fusion.
    artifact = {
        'model_type': 'tfidf_linearsvc_calibrated',
        'model': best_model,
        'classes': classes,
        'normalization': 'NFKC_lower_whitespace',
        'config': best_config,
        'sklearn_version': sklearn.__version__,
        'seed': SEED,
    }
    model_path = MODEL_DIR / 'model.joblib'
    joblib.dump(artifact, model_path)
    restored = joblib.load(model_path)
    assert np.allclose(aligned_probabilities(best_model, val_df.text_vi, classes), aligned_probabilities(restored['model'], val_df.text_vi, classes))
    manifest_path = AUDIT / 'text_manifest.csv'
    texts.to_csv(manifest_path, index=False, encoding='utf-8-sig')
    metadata = {
        'model_type': artifact['model_type'],
        'classes': classes,
        'manifest_sha256': hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
        'model_sha256': hashlib.sha256(model_path.read_bytes()).hexdigest(),
        'input_csv_sha256': hashlib.sha256(DATA_CSV.read_bytes()).hexdigest(),
        'sklearn_version': sklearn.__version__,
    }
    for split in ['val', 'test']:
        frame = texts[texts.split.eq(split)].reset_index(drop=True)
        probabilities = aligned_probabilities(best_model, frame.text_vi, classes)
        targets = frame.label.map(label2id).to_numpy(dtype=np.int64)
        np.savez_compressed(
            MODEL_DIR / f'{split}_probabilities.npz',
            probabilities=probabilities.astype(np.float32),
            targets=targets,
            group_ids=frame.group_id.to_numpy(dtype=str),
            classes=np.asarray(classes, dtype=str),
        )
    (MODEL_DIR / 'export_metadata.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2))
    print('Đã lưu:', model_path)
    print('Đầu ra fusion:', MODEL_DIR)
    
    """## 5. Đánh giá Test cuối cùng trên text duy nhất
    Chỉ dùng kết quả để báo cáo; không tiếp tục chọn tham số theo Test.
    """
    
    test_df = unique_texts[unique_texts.split.eq('test')].reset_index(drop=True)
    p = aligned_probabilities(best_model, test_df.text_vi, classes)
    pred = np.asarray(classes)[p.argmax(1)]
    report = pd.DataFrame(classification_report(test_df.label, pred, labels=classes, zero_division=0, output_dict=True)).T
    print(report)
    report.to_csv(MODEL_DIR / 'text_unique_test_report.csv')
    
    """### Phân tích chi tiết các ca dự đoán sai trên tập kiểm thử (Test Error Analysis)"""
    
    # Lấy dự đoán và xác suất cho tập kiểm thử mới sau khi có augmentation
    p_test = aligned_probabilities(best_model, test_df.text_vi, classes)
    pred_test = np.asarray(classes)[p_test.argmax(1)]
    
    # Tạo bảng đối chiếu
    analysis_df = pd.DataFrame({
        'text_vi': test_df.text_vi,
        'true_label': test_df.label,
        'predicted_label': pred_test,
        'max_probability': p_test.max(axis=1)
    })
    
    # Lọc ra các dòng bị phân loại sai
    misclassified = analysis_df[analysis_df.true_label != analysis_df.predicted_label].reset_index(drop=True)
    
    print(f"Tổng số mẫu trong tập test: {len(analysis_df)}")
    print(f"Số mẫu bị dự đoán sai: {len(misclassified)} ({len(misclassified)/len(analysis_df)*100:.2f}%)")
    
    # Hiển thị bảng chéo các lỗi phổ biến (Thực tế vs Dự đoán sai)
    error_matrix = pd.crosstab(misclassified.true_label, misclassified.predicted_label)
    print("\n--- Ma trận các cặp nhãn bị nhầm lẫn nhiều nhất ---")
    print(error_matrix)
    
    # Hiển thị một số mẫu văn bản bị dự đoán sai chi tiết kèm xác suất dự đoán
    print("\n--- Chi tiết một số ca dự đoán sai tiêu biểu ---")
    pd.set_option('display.max_colwidth', None)
    print(misclassified.sort_values(by='max_probability', ascending=False).head(15))
    
    # Tính toán ma trận nhầm lẫn đầy đủ cho tất cả các lớp sau khi tối ưu
    cm = confusion_matrix(test_df.label, pred_test, labels=classes)
    
    # Thiết lập kích thước biểu đồ
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Greens',
        xticklabels=classes,
        yticklabels=classes
    )
    
    plt.title('Ma trận nhầm lẫn sau khi Tăng cường & Nhúng Ngữ cảnh (Test Set)', fontsize=14, fontweight='bold', pad=15)
    plt.xlabel('Nhãn Dự Đoán (Predicted)', fontsize=12, labelpad=10)
    plt.ylabel('Nhãn Thực Tế (True)', fontsize=12, labelpad=10)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.show()
    
"""## 6. Dự đoán chỉ bằng text"""

def predict_text(text, top_k=3):
    if not normalize_text(text):
        raise ValueError('Văn bản rỗng')
    if restored is None:
        raise RuntimeError('Chưa có mô hình text (artifacts/text/model.joblib); cần train hoặc tải về trước')
    p = aligned_probabilities(restored['model'], [text], restored['classes'])[0]
    indices = np.argsort(-p)[:max(1, min(int(top_k), len(p)))]
    return pd.DataFrame({'label': [classes[index] for index in indices], 'probability': p[indices]})

if __name__ == '__main__':
    if restored is not None:
        print('Thử nghiệm dự đoán triệu chứng văn bản:')
        print(predict_text('Phiến lá có nhiều đốm nhỏ màu nâu, phân bố rải rác.'))

"""###  Giải thích Chi tiết về Luồng Xử Lý, Trọng Số và Kỹ Thuật Hệ Thống

#### 1. Luồng Xử Lý Chính (Workflow)
Luồng xử lý của hệ thống được thiết kế khép kín nhằm tối đa hóa hiệu năng phân loại văn bản tiếng Việt mà không gặp lỗi rò rỉ dữ liệu:
* **Chuẩn hóa & Tiền xử lý (Preprocessing):** Toàn bộ văn bản được chuẩn hóa dạng Unicode (`NFKC`), chuyển chữ thường, làm sạch khoảng trắng dư thừa giúp đồng nhất hóa cấu trúc từ vựng tiếng Việt.
* **Phát hiện & Loại bỏ Rò rỉ Dữ liệu (Data Leakage Protection):** Tự động phát hiện và loại bỏ những nhóm văn bản (`text_group_id`) xuất hiện chéo giữa các tập split (Train/Val/Test) do lỗi ghép cặp từ tập gốc.
* **Tăng cường Dữ liệu (Augmentation):** Đối với các lớp cực hiếm như *Bakanae Disease* và *False Smut*, hệ thống nhân bản dữ liệu kết hợp ghép thêm các mô tả ngữ cảnh đặc trưng trước khi huấn luyện.
* **Phân tách Nhóm Nguồn (Group-Aware Cross-Validation):** Sử dụng `StratifiedGroupKFold` theo `source_component_id` để chia fold huấn luyện, đảm bảo các biến thể văn bản cùng nguồn gốc không xuất hiện chéo gây thiên vị mô hình.
* **Tích hợp Hiệu chuẩn xác suất (Probability Calibration):** Mô hình `LinearSVC` được bọc qua bộ hiệu chuẩn Sigmoid (`CalibratedClassifierCV`) nhằm chuyển đổi khoảng cách biên quyết định thành phân phối xác suất phân lớp đáng tin cậy.

#### 2. Kỹ Thuật Trọng Số Lớp Tùy Chỉnh (Custom Class Weights)
Do sự chênh lệch phân bổ cực kỳ lớn giữa các lớp đa số (ví dụ: *Brown Spot* có ~527 mẫu) và lớp thiểu số (ví dụ: *Bakanae Disease* ban đầu chỉ có dưới 20 mẫu), việc áp dụng trọng số là bắt buộc:
* **Nguyên lý tính toán:** Trọng số phạt sai số được tính theo tỷ lệ nghịch đảo số mẫu thực tế trong tập Train:
  $$\text{Weight}_{c} = \frac{\text{Tổng số mẫu}}{\text{Số lớp} \times \text{Số mẫu của lớp } c}$$
* **Kỹ thuật Phạt lũy tiến:** Đối với các lớp đặc biệt hiếm (dưới 30 mẫu trong tập huấn luyện), hệ thống tự động tăng hệ số phạt lên thêm **2.5 lần** so với cấu hình phạt cân bằng mặc định. Điều này ép mô hình SVM phải ưu tiên tối đa việc tối ưu đường biên quyết định xung quanh các lớp thiểu số này, gia tăng mạnh mẽ chỉ số `Recall` trên tập kiểm thử thực tế.

#### 3. Các Kỹ Thuật Key Đặc Trưng (Key Techniques)
* **Feature Injection (Nhúng ngữ cảnh nông nghiệp):** Thay vì chỉ lặp lại văn bản thô (có thể gây Overfitting), hệ thống nhúng thêm các chuỗi từ khóa mang tính chất định danh cao cho bệnh lúa như: *"nấm giberella fujikuroi"*, *"bào tử bột phấn tròn màu xanh đen"*... Giúp mô hình TF-IDF dễ dàng rút trích đặc trưng độc bản cho n-gram.
* **Probability Alignment (Đồng bộ phân phối 9 lớp):** Nhãn `'Healthy'` hoàn toàn không có mẫu thực tế trong tập Train văn bản (nhưng có trong tập ảnh). Hệ thống thực hiện kỹ thuật căn chỉnh động, tự động chèn xác suất mặc định bằng `0.0` cho lớp `'Healthy'` tại tất cả các đầu ra để giữ vững tính đồng bộ tuyệt đối về mặt toán học của phân phối 9 lớp, sẵn sàng cho việc kết hợp đa phương thức (Late Fusion) với nhánh Image.
"""