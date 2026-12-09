from pathlib import Path
from typing import List, Dict
import os

class Settings:
    PROJECT_NAME: str = "Rice Disease Prediction API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"

    # Base paths
    # Resolve project root relative to this config file: backend/app/core -> project root
    APP_DIR: Path = Path(__file__).resolve().parent.parent
    BACKEND_DIR: Path = APP_DIR.parent
    PROJECT_ROOT: Path = BACKEND_DIR.parent

    # Database path (SQLite)
    DATABASE_PATH: Path = Path(
        os.environ.get("RICESENSE_DB_PATH", str(BACKEND_DIR / "data" / "ricesense.db"))
    )

    # Artifact paths
    ARTIFACTS_DIR: Path = PROJECT_ROOT / "artifacts"
    IMAGE_MODEL_PATH: Path = ARTIFACTS_DIR / "image" / "best.pt"
    IMAGE_CLASSIFIER_PATH: Path = ARTIFACTS_DIR / "image" / "efficientnet_logistic_classifier.joblib"
    TORCH_CACHE_DIR: Path = ARTIFACTS_DIR / "torch_cache"
    YOLO_CONFIG_DIR: Path = ARTIFACTS_DIR / "yolo_config"
    TEXT_MODEL_PATH: Path = ARTIFACTS_DIR / "text" / "model.joblib"
    FUSION_MODEL_PATH: Path = ARTIFACTS_DIR / "fusion" / "gate_best.pt"
    FUSION_CONFIG_PATH: Path = ARTIFACTS_DIR / "fusion" / "fusion_config.json"

    # Processing configs
    IMG_SIZE: int = 224
    DEFAULT_TOP_K: int = 9  # trả về xác suất của từng bệnh (toàn bộ 9 lớp)

    # Multimodal Calibration & Strategy Settings
    IMAGE_TEMPERATURE: float = 1.25      # Nhiệt độ cân bằng giữ độ sắc nét của xác suất dự đoán
    TEXT_TEMPERATURE: float = 1.0
    DEFAULT_STRATEGY: str = "auto"       # Máy tự động so sánh và chọn phương án tối ưu nhất (Gated vs Weighted)
    FUSION_ALPHA: float = 0.50           # Trọng số cơ sở kết hợp Đa phương thức

    # CORS settings
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*",
    ]

    # Target disease classes
    CLASSES: List[str] = [
        "Bacterial Leaf Blight",
        "Bakanae Disease",
        "Blast",
        "Brown Spot",
        "False Smut",
        "Healthy",
        "Leaf Scald",
        "Narrow Brown Spot",
        "Sheath Blight"
    ]

    # Disease details in Vietnamese
    DISEASE_INFO: Dict[str, Dict[str, str]] = {
        "Bacterial Leaf Blight": {
            "name_vi": "Bệnh bạc lá / Cháy lá",
            "cause": "Vi khuẩn Xanthomonas oryzae pv. oryzae",
            "symptoms": "Vết bệnh bắt đầu từ rìa mép lá màu xanh đậm úng nước, sau đó chuyển sang màu xám trắng hoặc vàng rơm, rìa lượn sóng.",
            "treatment": "Tháo cạn nước, ngừng bón đạm, phun thuốc đặc trị vi khuẩn như Bronopol, Ningnanmycin hoặc hoạt chất gốc đồng."
        },
        "Bakanae Disease": {
            "name_vi": "Bệnh lúa von (Thối mạ)",
            "cause": "Nấm Fusarium fujikuroi (Gibberella fujikuroi)",
            "symptoms": "Cây vươn cao bất thường, thân cây ốm yếu, màu xanh nhạt hoặc vàng nhạt, rễ bất định mọc ở các đốt trên.",
            "treatment": "Xử lý giống trước khi gieo sạ bằng thuốc trừ nấm (Carbendazim, Thiram), nhổ bỏ cây bệnh tiêu hủy."
        },
        "Blast": {
            "name_vi": "Bệnh đạo ôn (Đạo ôn lá / Cổ bông)",
            "cause": "Nấm Pyricularia oryzae (Magnaporthe oryzae)",
            "symptoms": "Vết bệnh hình thoi hoặc mắt én, tâm màu xám trắng, viền ngoài màu nâu đậm hoặc đỏ nâu.",
            "treatment": "Giữ đủ nước trên ruộng, ngưng bón đạm, phun thuốc hoạt chất Tricyclazole, Isoprothiolane, Fenoxanil."
        },
        "Brown Spot": {
            "name_vi": "Bệnh đốm nâu (Tiêm lửa)",
            "cause": "Nấm Bipolaris oryzae (Cochliobolus miyabeanus)",
            "symptoms": "Đốm tròn hoặc bầu dục màu nâu sẫm trên phiến lá, hạt lúa bị lem đốm nâu.",
            "treatment": "Bón phân cân đối N-P-K, bổ sung kali và vôi khử chua, phun thuốc chứa Mancozeb, Azoxystrobin hoặc Difenoconazole."
        },
        "False Smut": {
            "name_vi": "Bệnh than vàng (Hoa cúc / Than phấn)",
            "cause": "Nấm Ustilaginoidea virens",
            "symptoms": "Các hạt lúa biến thành khối phấn hình cầu màu vàng cam, sau chuyển sang màu xanh lục sẫm hoặc đen xốp.",
            "treatment": "Phun phòng khi lúa sắp trổ lác đác và sau khi trổ đều bằng các thuốc gốc đồng, Hexaconazole hoặc Propiconazole."
        },
        "Healthy": {
            "name_vi": "Lúa khỏe mạnh",
            "cause": "Không phát hiện mầm bệnh gây hại",
            "symptoms": "Lá có màu xanh tự nhiên, đồng đều, không xuất hiện các đốm hay tổn thương mô lá.",
            "treatment": "Duy trì chế độ dinh dưỡng cân đối và theo dõi định kỳ để phòng ngừa sâu bệnh."
        },
        "Leaf Scald": {
            "name_vi": "Bệnh cháy bìa lá",
            "cause": "Nấm Microdochium oryzae (Rhynchosporium oryzae)",
            "symptoms": "Vết bệnh từ chóp lá hoặc mép lá lan xuống thành các vệt gợn sóng xen kẽ các dải màu nâu nhạt và nâu sẫm như vảy cá.",
            "treatment": "Vệ sinh đồng ruộng, tránh bón thừa đạm, phun thuốc có hoạt chất Benomyl, Carbendazim hoặc Propiconazole."
        },
        "Narrow Brown Spot": {
            "name_vi": "Bệnh đốm nâu hẹp",
            "cause": "Nấm Cercospora janseana (Cercospora oryzae)",
            "symptoms": "Vết bệnh dạng sọc ngắn, hẹp, chạy dọc song song theo gân lá, màu nâu đỏ hoặc nâu nhạt.",
            "treatment": "Bón phân kali đầy đủ, xử lý tàn dư cây trồng, phun phòng trừ bằng thuốc gốc Azoxystrobin, Difenoconazole."
        },
        "Sheath Blight": {
            "name_vi": "Bệnh đốm vằn (Khô vằn)",
            "cause": "Nấm Rhizoctonia solani",
            "symptoms": "Vết loang lổ hình da hổ/vằn vện màu xám lục viền nâu xuất hiện ở bẹ lá sát mặt nước, sau lan lên phiến lá.",
            "treatment": "Không sạ quá dày, bón phân cân đối, phun thuốc chứa Validamycin, Hexaconazole hoặc Validamycin phối hợp."
        }
    }

settings = Settings()
