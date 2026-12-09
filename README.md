# RiceDiseaseApp — Hệ thống Chẩn đoán Bệnh hại Lúa Đa Phương Thức

Hệ thống ứng dụng trí tuệ nhân tạo hỗ trợ nhận diện và chẩn đoán **9 loại bệnh hại lúa** phổ biến dựa trên kỹ thuật **Late Fusion đa phương thức** kết hợp giữa:
1. **Thị giác máy tính (Computer Vision):** Mô hình `EfficientNet-B0` phân tích ảnh chụp tổn thương trên phiến lá, bẹ lá hoặc hạt lúa.
2. **Xử lý ngôn ngữ tự nhiên (NLP):** Mô hình `LinearSVC` với tiền xử lý `TF-IDF` và hiệu chuẩn nhiệt độ (Temperature Scaling) để phân tích mô tả triệu chứng do nông dân hoặc kỹ sư nông nghiệp cung cấp.
3. **Late Fusion:** Kết hợp xác suất đầu ra của 2 nhánh thông qua các chiến lược: **Weighted Fusion**, **Gated Neural Fusion** hoặc **Average Fusion**.

---

## Cấu trúc thư mục dự án

```text
RiceDiseaseApp/
├── src/                       # Code gốc xử lý và huấn luyện từ Colab
│   ├── image.py               # Tiền xử lý, huấn luyện và kiểm thử EfficientNet-B0
│   ├── text.py                # Tiền xử lý TF-IDF và huấn luyện LinearSVC
│   └── late_fusion.py         # Huấn luyện mô hình Late Fusion (Gated, Weighted)
│
├── artifacts/                 # Model đã train và metadata xuất khẩu
│   ├── image/
│   │   ├── best.pt            # Trọng số checkpoint tốt nhất của EfficientNet-B0
│   │   └── export_metadata.json
│   ├── text/
│   │   ├── model.joblib       # Pipeline TF-IDF + Calibrated LinearSVC đã huấn luyện
│   │   └── export_metadata.json
│   └── fusion/
│       ├── gate_best.pt       # Trọng số mạng Gated Fusion
│       └── fusion_config.json # Cấu hình nhiệt độ calibration, alpha và nhãn lớp
│
├── backend/                   # FastAPI — Dịch vụ API xử lý dự đoán
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # Khởi tạo FastAPI app, middleware CORS và routes
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── predict.py     # Endpoints: /api/predict, /api/classes, /api/health
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   └── config.py      # Cấu hình đường dẫn artifacts, danh sách 9 bệnh, tư vấn
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── networks.py    # Kiến trúc mạng ImageNet, GatedFusion và Pydantic schemas
│   │   └── services/
│   │       ├── __init__.py
│   │       └── inference.py   # Dịch vụ suy luận đa phương thức & trích xuất Top-K
│   └── requirements.txt
│
├── frontend/                  # React — Giao diện web người dùng (Vite)
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ImageUpload.jsx      # Kéo thả tải ảnh và xem trước
│   │   │   ├── SymptomInput.jsx     # Nhập văn bản triệu chứng & gợi ý nhanh
│   │   │   └── PredictionResult.jsx # Trực quan hóa xác suất Top-K & hướng dẫn nông nghiệp
│   │   ├── services/
│   │   │   └── api.js         # Axios client gọi API backend
│   │   ├── App.jsx            # Điều phối trạng thái và giao diện chính
│   │   ├── main.jsx           # Entry point của React
│   │   └── index.css          # Phong cách thiết kế hiện đại, responsive
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── samples/                   # Dữ liệu mẫu phục vụ kiểm thử nhanh
│   ├── bacterial_leaf_blight_sample.jpg
│   ├── brown_spot_sample.jpg
│   ├── healthy_leaf_sample.jpg
│   └── test_symptoms.json     # Các câu mô tả triệu chứng mẫu theo từng bệnh
├── .gitignore
└── README.md
```

---

## 9 Nhãn bệnh hại lúa được hỗ trợ

1. **Bacterial Leaf Blight:** Bệnh cháy bìa lá (Bạc lá vi khuẩn do *Xanthomonas oryzae*)
2. **Bakanae Disease:** Bệnh lúa von (Thối mạ do *Fusarium fujikuroi*)
3. **Blast:** Bệnh đạo ôn lá / cổ bông (*Pyricularia oryzae*)
4. **Brown Spot:** Bệnh đốm nâu (*Bipolaris oryzae*)
5. **False Smut:** Bệnh than vàng (Hoa cúc do *Ustilaginoidea virens*)
6. **Healthy:** Cây lúa khỏe mạnh, không nhiễm bệnh
7. **Leaf Scald:** Bệnh đốm sọc lá (Gạch nâu do *Microdochium oryzae*)
8. **Narrow Brown Spot:** Bệnh đốm nâu hẹp (*Cercospora janseana*)
9. **Sheath Blight:** Bệnh đốm vằn / Khô vằn (*Rhizoctonia solani*)

---

## Hướng dẫn cài đặt và khởi chạy

### 1. Khởi chạy Backend (FastAPI)

#### Bước 1: Mở terminal tại thư mục gốc dự án và cài đặt thư viện phụ thuộc:
```bash
cd backend
pip install -r requirements.txt
```

> **Lưu ý PyTorch:** Nếu bạn sử dụng GPU NVIDIA CUDA, có thể cài PyTorch bản phù hợp từ [pytorch.org](https://pytorch.org):
> ```bash
> pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
> ```

#### Bước 2: Khởi chạy máy chủ API:
```bash
# Đứng tại thư mục backend:
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
- API Swagger UI tự động tại: `http://localhost:8000/docs`
- Kiểm tra trạng thái hệ thống: `http://localhost:8000/api/health`

---

### 2. Khởi chạy Frontend (React + Vite)

#### Bước 1: Mở terminal tại thư mục `frontend`:
```bash
cd frontend
npm install
```

#### Bước 2: Khởi động máy chủ phát triển Vite:
```bash
npm run dev
```
- Mở trình duyệt tại: `http://localhost:5173`

---

## Các chế độ chẩn đoán

1. **Đa phương thức (Multimodal - Khuyên dùng):**
   - Tải lên ảnh lá lúa kèm theo mô tả triệu chứng quan sát thực địa.
   - Kết hợp kết quả từ cả 2 nhánh giúp giảm nhầm lẫn giữa các bệnh có biểu hiện vết bệnh tương đồng (như đốm nâu vs đốm nâu hẹp).
2. **Chỉ dùng Ảnh (Image Only):**
   - Phù hợp khi người dùng chỉ chụp ảnh trực tiếp ngoài đồng ruộng.
3. **Chỉ dùng Triệu chứng (Text Only):**
   - Phù hợp khi chỉ quan sát và mô tả triệu chứng mà không có ảnh chụp rõ nét.
