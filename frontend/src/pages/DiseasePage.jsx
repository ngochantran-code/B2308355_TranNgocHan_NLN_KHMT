import React, { useEffect, useState } from 'react';
import apiService from '../services/api';
import { slugFor } from '../data/diseases';
import DiseaseDetails from '../components/DiseaseDetails';
import DiseaseGallery from '../components/DiseaseGallery';

const QUICK_SECTIONS = [
  { id: 'sec-facts', label: '📋 Hồ sơ kỹ thuật' },
  { id: 'sec-gallery', label: '🖼️ Ảnh thực địa' },
  { id: 'sec-differential', label: '⚖️ Phân biệt bệnh dễ nhầm' },
  { id: 'sec-mechanism', label: '🔬 Cơ chế & Triệu chứng' },
  { id: 'sec-ipm', label: '🛡️ Dinh dưỡng & Hoạt chất' },
  { id: 'sec-stages', label: '🌱 Phác đồ 4 giai đoạn' },
  { id: 'sec-scouting', label: '🧭 Thăm đồng & 4 Đúng' },
];

export default function DiseasePage({ slug }) {
  const [disease, setDisease] = useState(null);
  const [relatedDiseases, setRelatedDiseases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [heroLightboxIndex, setHeroLightboxIndex] = useState(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    setDisease(null);
    setHeroLightboxIndex(null);

    Promise.all([
      apiService.getDiseaseBySlug(slug),
      apiService.getDiseases({ homeOnly: false }).catch(() => ({ items: [] })),
    ])
      .then(([data, allData]) => {
        if (cancelled) return;
        setDisease(data);
        const others = (allData.items || []).filter((item) => item.key !== data.key);
        setRelatedDiseases(others);
      })
      .catch((err) => {
        if (cancelled) return;
        if (err.response?.status === 404) {
          setError('not_found');
        } else {
          console.error(err);
          setError('network');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [slug]);

  const scrollToSection = (sectionId) => {
    const el = document.getElementById(sectionId);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  if (loading) {
    return (
      <div className="card" style={{ textAlign: 'center', color: '#64748b' }}>
        Đang tải hồ sơ bệnh học chi tiết từ cơ sở dữ liệu...
      </div>
    );
  }

  if (error === 'network') {
    return (
      <div className="card">
        <div className="card-title"><span>⚠️ Không thể kết nối máy chủ</span></div>
        <p style={{ marginBottom: '12px' }}>Không thể tải dữ liệu bệnh từ cơ sở dữ liệu. Hãy kiểm tra backend đang chạy.</p>
        <a className="btn-secondary" href="#/">← Về trang chủ</a>
      </div>
    );
  }

  if (!disease || error === 'not_found') {
    return (
      <div className="card">
        <div className="card-title"><span>Không tìm thấy trang bệnh</span></div>
        <p style={{ marginBottom: '12px' }}>Trang bệnh bạn tìm không tồn tại trong cơ sở dữ liệu.</p>
        <a className="btn-secondary" href="#/">← Về trang chủ</a>
      </div>
    );
  }

  const images = disease.images || [];
  const heroImage = images[0] || null;
  const meta = disease.meta || {};
  const tone = meta.severity_tone || 'moderate';

  const factItems = [
    { label: 'Nhóm tác nhân gây hại', value: meta.pathogen_type || disease.short_cause },
    { label: 'Mức độ nguy hiểm', value: meta.severity, highlight: true },
    { label: 'Nguy cơ thất thoát năng suất', value: meta.yield_loss },
    { label: 'Bộ phận cây bị tấn công', value: meta.affected_parts },
    { label: 'Giai đoạn mẫn cảm nhất', value: meta.peak_stage },
    { label: 'Con đường lây lan chính', value: meta.transmission },
    { label: 'Ngưỡng thời tiết kích phát', value: meta.weather_trigger, wide: true },
  ].filter((item) => item.value);

  return (
    <div className="disease-page">
      <a className="back-link" href="#/">← Quay lại danh mục bệnh trên Trang chủ</a>

      {/* Khối Hero Tổng quan */}
      <div className="card disease-hero">
        <div className="disease-hero-info">
          <div className="disease-hero-badges">
            <span className="disease-hero-tag">Hồ sơ bệnh học chuyên sâu</span>
            {meta.severity && (
              <span className={`severity-pill ${tone}`}>
                Mức độ: {meta.severity.split('(')[0].trim()}
              </span>
            )}
          </div>

          <h2>{disease.name_vi}</h2>
          <div className="disease-card-sci">
            Tên khoa học: {disease.scientific} &bull; Mã lớp AI: <strong>{disease.key}</strong>
          </div>
          <p>{disease.summary}</p>

          {disease.short_symptoms && (
            <div className="disease-hero-quick">
              <strong>🔍 Nhận diện nhanh ngoài đồng:</strong> {disease.short_symptoms}
            </div>
          )}

          {disease.short_treatment && (
            <div className="disease-hero-quick treatment">
              <strong>💊 Hướng xử lý ưu tiên:</strong> {disease.short_treatment}
            </div>
          )}

          <div className="disease-hero-cta-row">
            <a className="btn-primary home-cta" href="#/diagnose" style={{ flex: 'none', padding: '10px 18px', fontSize: '14px' }}>
              📷 Tải ảnh lá lúa lên để AI chẩn đoán
            </a>
          </div>
        </div>

        {heroImage && (
          <div
            className="disease-hero-cover"
            onClick={() => setHeroLightboxIndex(0)}
            role="button"
            tabIndex={0}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') setHeroLightboxIndex(0);
            }}
          >
            <img src={heroImage.src} alt={heroImage.caption || disease.name_vi} />
            <div className="disease-hero-cover-caption">
              <span>🔍 Nhấn để xem bộ {images.length} ảnh phóng to</span>
            </div>
          </div>
        )}
      </div>

      {/* Thanh điều hướng mục lục nhanh */}
      <div className="quick-jump-bar">
        {QUICK_SECTIONS.map((sec) => (
          <button
            type="button"
            key={sec.id}
            className="quick-jump-btn"
            onClick={() => scrollToSection(sec.id)}
          >
            {sec.label}
          </button>
        ))}
      </div>

      {/* Bảng Hồ sơ Kỹ thuật Nhanh (Fact Sheet) */}
      {factItems.length > 0 && (
        <div id="sec-facts" className="card section-anchor" style={{ marginBottom: '18px' }}>
          <div className="detail-title">📋 Bảng tóm tắt thông số dịch hại & sinh thái bệnh</div>
          <div className="fact-sheet-grid">
            {factItems.map((fact) => (
              <div
                key={fact.label}
                className={`fact-card ${fact.wide ? 'wide' : ''} ${fact.highlight ? `tone-${tone}` : ''}`}
              >
                <span className="fact-label">{fact.label}</span>
                <strong className="fact-value">{fact.value}</strong>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Bộ sưu tập 6 Hình ảnh Thực địa */}
      <div id="sec-gallery" className="card section-anchor" style={{ marginBottom: '18px' }}>
        <div className="gallery-header-bar">
          <div className="detail-title" style={{ marginBottom: 0 }}>
            🖼️ Bộ sưu tập hình ảnh nhận diện thực địa ({images.length} ảnh)
          </div>
          <span className="gallery-sub-hint">Nhấn vào bất kỳ ảnh nào để xem kích thước lớn và chú thích chi tiết</span>
        </div>

        <DiseaseGallery
          images={images}
          max={12}
          size="large"
          interactive
          initialLightboxIndex={heroLightboxIndex}
          onCloseExternal={() => setHeroLightboxIndex(null)}
        />
      </div>

      {/* Toàn bộ nội dung Chuyên sâu, Phân biệt, IPM, 4 Giai đoạn & Thăm đồng */}
      <div className="card" style={{ marginBottom: '22px' }}>
        <DiseaseDetails disease={disease} compact={false} />
      </div>

      {/* Danh mục Tra cứu Nhanh Các Bệnh Khác */}
      {relatedDiseases.length > 0 && (
        <div className="card" style={{ marginBottom: '18px' }}>
          <div className="detail-title">🌾 Tra cứu đối chiếu các bệnh hại lúa khác</div>
          <div className="related-diseases-grid">
            {relatedDiseases.map((rel) => {
              const relSlug = rel.slug || slugFor(rel.key);
              const thumb = (rel.images || [])[0];
              return (
                <a className="related-disease-item" key={rel.key} href={`#/disease/${relSlug}`}>
                  {thumb && <img src={thumb.src} alt={rel.name_vi} loading="lazy" />}
                  <div className="related-disease-text">
                    <strong>{rel.name_vi}</strong>
                    <span>{rel.key}</span>
                  </div>
                </a>
              );
            })}
          </div>
        </div>
      )}

      <div className="action-buttons">
        <a className="btn-primary home-cta" href="#/diagnose">Chẩn đoán ảnh lá lúa ngay</a>
        <a className="btn-secondary" href="#/" style={{ textDecoration: 'none', textAlign: 'center' }}>Về trang chủ</a>
      </div>
    </div>
  );
}
