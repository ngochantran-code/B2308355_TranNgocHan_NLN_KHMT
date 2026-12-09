import React, { useEffect, useState } from 'react';
import apiService from '../services/api';
import { slugFor } from '../data/diseases';
import DiseaseDetails from '../components/DiseaseDetails';
import DiseaseGallery from '../components/DiseaseGallery';

const STEPS = [
  { icon: '📷', title: 'Chụp ảnh lá lúa', text: 'Chụp cận cảnh vết bệnh (khoảng 10–20 cm), đủ sáng, vết bệnh nằm giữa khung hình.' },
  { icon: '✍️', title: 'Mô tả triệu chứng', text: 'Có thể nhập thêm mô tả bằng chữ. Kết hợp ảnh và mô tả giúp kết quả đáng tin cậy hơn.' },
  { icon: '🔬', title: 'Nhận kết quả', text: 'Hệ thống cắt vùng vết bệnh, dự đoán xác suất cho từng bệnh và gợi ý hướng phòng trị.' },
];

function DiseaseCard({ disease, expanded, onToggle }) {
  const images = disease.images || [];
  const slug = disease.slug || slugFor(disease.key);

  return (
    <div className={`disease-card card ${expanded ? 'expanded' : ''}`}>
      <button
        type="button"
        className="disease-card-head"
        onClick={onToggle}
        aria-expanded={expanded}
      >
        {!expanded && <DiseaseGallery images={images} max={3} size="small" />}
        <div className="disease-card-meta">
          <div className="disease-card-name">{disease.name_vi}</div>
          <div className="disease-card-sci">{disease.scientific}</div>
          <p>{disease.summary}</p>
          <div className="disease-card-footer">
            <span className="disease-card-link">
              {expanded ? 'Thu gọn thông tin ▲' : 'Xem ảnh thực tế, triệu chứng & phác đồ ▼'}
            </span>
          </div>
        </div>
      </button>

      {expanded && (
        <div className="disease-card-body">
          <div className="expanded-gallery-block">
            <div className="detail-title">
              Hình ảnh nhận diện thực tế ({images.length} ảnh — nhấn vào ảnh để phóng to)
            </div>
            <DiseaseGallery images={images} max={6} size="large" interactive />
          </div>

          <DiseaseDetails disease={disease} compact />

          <div className="disease-card-actions">
            <a className="btn-primary home-cta" href={`#/disease/${slug}`} style={{ flex: 'none', padding: '10px 18px', fontSize: '14px' }}>
              Mở trang chi tiết bệnh {disease.name_vi} →
            </a>
            <a className="btn-secondary" href="#/diagnose" style={{ flex: 'none', padding: '10px 16px', textDecoration: 'none' }}>
              Chẩn đoán thử ngay
            </a>
          </div>
        </div>
      )}
    </div>
  );
}

export default function HomePage() {
  const [diseases, setDiseases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [openKey, setOpenKey] = useState(null);

  const loadDiseases = () => {
    setLoading(true);
    setError(null);
    apiService
      .getDiseases({ homeOnly: true })
      .then((data) => {
        setDiseases(data.items || []);
      })
      .catch((err) => {
        console.error(err);
        setError('Không thể tải danh sách bệnh từ cơ sở dữ liệu. Hãy kiểm tra máy chủ backend đang chạy.');
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadDiseases();
  }, []);

  return (
    <div>
      <section className="home-hero">
        <h2>Nhận diện bệnh hại lúa từ ảnh và mô tả triệu chứng</h2>
        <p>
          RiceSense kết hợp phân tích ảnh lá và mô tả bằng chữ để gợi ý bệnh có khả năng cao nhất,
          kèm bộ ảnh mẫu thực địa và cách phòng trừ theo từng giai đoạn sinh trưởng của cây lúa.
        </p>
        <a className="btn-primary home-cta" href="#/diagnose">Chẩn đoán ngay</a>
      </section>

      <section className="home-section">
        <h3>Cách sử dụng</h3>
        <div className="home-steps">
          {STEPS.map((step) => (
            <div className="home-step card" key={step.title}>
              <div className="home-step-icon">{step.icon}</div>
              <strong>{step.title}</strong>
              <p>{step.text}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="home-section">
        <div className="section-header-row">
          <div>
            <h3>Cẩm nang hình ảnh các bệnh thường gặp trên cây lúa</h3>
            <p className="home-hint">
              Nhấn vào thẻ bệnh bất kỳ để xem bộ ảnh vết bệnh độ nét cao, triệu chứng nhận biết và phác đồ phòng trị 4 giai đoạn.
            </p>
          </div>
          <a className="healthy-ref-pill" href="#/disease/healthy">
            🌿 Xem mẫu lá lúa khỏe mạnh đối chứng →
          </a>
        </div>

        {loading && (
          <div className="card" style={{ textAlign: 'center', color: '#64748b' }}>
            Đang tải danh sách bệnh và hình ảnh từ cơ sở dữ liệu...
          </div>
        )}

        {error && !loading && (
          <div className="alert-error" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '12px' }}>
            <span>⚠️ {error}</span>
            <button type="button" className="btn-secondary" onClick={loadDiseases}>
              Thử lại
            </button>
          </div>
        )}

        {!loading && !error && (
          <div className="disease-grid">
            {diseases.map((disease) => (
              <DiseaseCard
                key={disease.key}
                disease={disease}
                expanded={openKey === disease.key}
                onToggle={() => setOpenKey(openKey === disease.key ? null : disease.key)}
              />
            ))}
          </div>
        )}
      </section>

      <section className="home-note">
        Kết quả của hệ thống chỉ mang tính hỗ trợ tham khảo, không thay thế chẩn đoán của chuyên gia bảo vệ thực vật.
        Mô hình chỉ nhận diện được các bệnh trong danh sách trên và chủ yếu trên phiến lá.
      </section>
    </div>
  );
}
