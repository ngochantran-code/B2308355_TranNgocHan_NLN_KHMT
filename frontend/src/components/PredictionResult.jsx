import React, { useState } from 'react';
import { slugFor } from '../data/diseases';

const MODE_LABELS = {
  'image+text_weighted': 'Đa phương thức (Weighted Late Fusion)',
  'image+text_gated': 'Đa phương thức (Gated Neural Fusion)',
  'image+text_average': 'Đa phương thức (Average Fusion)',
  'image_only': 'Đơn phương thức (Chỉ sử dụng Hình ảnh)',
  'text_only': 'Đơn phương thức (Chỉ sử dụng Văn bản triệu chứng)',
};

const FUSION_METHOD_LABELS = {
  gated: 'Gated Neural Fusion',
  weighted: 'Weighted Late Fusion',
  average: 'Average Fusion',
};

export default function PredictionResult({ result }) {
  const [activeStageIdx, setActiveStageIdx] = useState(0);

  if (!result || !result.success) return null;

  const modeLabel = MODE_LABELS[result.mode] || result.mode;
  const isMultimodal = result.mode.startsWith('image+text');
  const diseaseSlug = result.disease_info?.slug || slugFor(result.prediction);
  const scientificName =
    result.scientific ||
    result.disease_info?.scientific ||
    result.disease_info?.cause ||
    result.prediction;

  const fusionKey =
    result.fusion_strategy ||
    (isMultimodal ? result.mode.replace('image+text_', '') : null);
  const fusionMethodName = FUSION_METHOD_LABELS[fusionKey] || modeLabel;

  const imgWeightPct =
    result.fusion_alpha !== null && result.fusion_alpha !== undefined
      ? (result.fusion_alpha * 100).toFixed(1)
      : null;
  const txtWeightPct =
    result.fusion_alpha !== null && result.fusion_alpha !== undefined
      ? ((1 - result.fusion_alpha) * 100).toFixed(1)
      : null;

  const stages = result.disease_info?.stages || [];
  const safeStageIdx = activeStageIdx < stages.length ? activeStageIdx : 0;
  const currentStage = stages[safeStageIdx] || null;
  const conditions = result.disease_info?.conditions || [];
  const causesList = result.disease_info?.causes || [];
  const symptomsList = result.disease_info?.symptoms_list || [];

  return (
    <div className="card" style={{ marginTop: '24px', border: '2px solid #bbf7d0' }}>
      <div className="card-title">
        <span>🔬</span>
        <span>Kết quả Phân loại Bệnh & Tư vấn Quản lý</span>
      </div>

      {/* 1. Kết quả phân loại: Tên bệnh, tên khoa học, xác suất dự đoán và chế độ suy luận */}
      <div className="result-header">
        <div>
          <span className="prediction-badge">Chế độ suy luận: {modeLabel}</span>
          <div className="prediction-name">{result.name_vi}</div>
          <div className="prediction-sci-row">
            <span>
              Tên khoa học: <em>{scientificName}</em>
            </span>
            <span className="prediction-class-tag">Nhãn lớp: {result.prediction}</span>
          </div>
          <a className="disease-link" href={`#/disease/${diseaseSlug}`}>
            📖 Tra cứu hồ sơ chi tiết bệnh, ảnh thực địa & bảng phân biệt bệnh dễ nhầm →
          </a>
        </div>

        <div className="confidence-display">
          <div className="confidence-number">
            {(result.confidence * 100).toFixed(1)}%
          </div>
          <div className="confidence-label">Xác suất dự đoán</div>
        </div>
      </div>

      {/* 2. Cảnh báo độ không chắc chắn */}
      {result.is_uncertain && (
        <div className="uncertainty-alert-box">
          <div className="uncertainty-alert-title">
            <span>⚠️</span>
            <span>Cảnh báo độ không chắc chắn của kết quả dự đoán</span>
          </div>
          <div className="uncertainty-alert-msg">{result.warning_message}</div>
          {result.recommendation && (
            <div className="uncertainty-alert-rec">💡 {result.recommendation}</div>
          )}
        </div>
      )}

      {/* 3. Trực quan hóa vùng quan tâm (ROI từ YOLO11s-seg) */}
      {result.preprocess_info?.preview_base64 && (
        <div className="roi-preview-panel">
          <img
            src={result.preprocess_info.preview_base64}
            alt="Hình ảnh phân đoạn vùng quan tâm YOLO11s-seg"
            className="roi-preview-img"
          />
          <div className="roi-preview-desc">
            <div className="roi-preview-header">
              <strong>🎯 Trực quan hóa vùng quan tâm (ROI)</strong>
              <span className="roi-method-pill">
                {result.preprocess_info.method === 'yolo11s-seg'
                  ? 'Phân đoạn YOLO11s-seg'
                  : `Tiền xử lý: ${result.preprocess_info.method}`}
              </span>
            </div>
            <p>
              {result.preprocess_info.method === 'yolo11s-seg' &&
                'Hình ảnh phân đoạn do mô hình YOLO11s-seg xử lý (đường viền xanh lá đánh dấu mặt nạ vùng lá/vết bệnh được trích xuất để đưa vào phân loại, phần nền ngoài vùng quan tâm đã được làm dịu).'}
              {result.preprocess_info.method === 'lesion' &&
                'Hệ thống tự động khoanh sát vùng có vết bệnh và loại bỏ nền nhiễu trước khi phân loại.'}
              {result.preprocess_info.method === 'leaf' &&
                'Không phát hiện vết bệnh tách biệt rõ, hệ thống trích xuất vùng phiến lá chính.'}
              {result.preprocess_info.method === 'center' &&
                'Hệ thống trích xuất vùng trung tâm của ảnh để đưa vào mô hình phân loại.'}
            </p>
            <div className="roi-meta-line">
              {result.preprocess_info.original_size && (
                <span>Ảnh gốc: {result.preprocess_info.original_size.join('×')} px</span>
              )}
              {result.preprocess_info.crop_size && (
                <span>• Vùng ROI trích xuất: {result.preprocess_info.crop_size.join('×')} px</span>
              )}
              {result.preprocess_info.model_input_size && (
                <span>• Chuẩn hóa đầu vào: {result.preprocess_info.model_input_size.join('×')} px</span>
              )}
            </div>
          </div>
        </div>
      )}

      {/* 4. Kết quả hợp nhất đa phương thức */}
      {isMultimodal && (
        <div className="fusion-panel">
          <div className="fusion-panel-title">
            🔗 Kết quả Hợp nhất Đa phương thức (Multimodal Late Fusion)
          </div>
          {result.auto_selected_reason && (
            <div className="fusion-reason-banner">🤖 {result.auto_selected_reason}</div>
          )}
          <div className="fusion-meta-grid">
            <div className="meta-item">
              <span className="meta-item-label">Phương pháp hợp nhất được chọn</span>
              <span className="meta-item-value highlight">{fusionMethodName}</span>
            </div>
            <div className="meta-item">
              <span className="meta-item-label">Dự đoán riêng nhánh Hình ảnh</span>
              <span className="meta-item-value">
                {result.image_top1_vi || result.image_top1 || 'N/A'}
                {result.image_top1 && (
                  <small className="meta-sub-code"> ({result.image_top1})</small>
                )}
              </span>
            </div>
            <div className="meta-item">
              <span className="meta-item-label">Dự đoán riêng nhánh Văn bản</span>
              <span className="meta-item-value">
                {result.text_top1_vi || result.text_top1 || 'N/A'}
                {result.text_top1 && (
                  <small className="meta-sub-code"> ({result.text_top1})</small>
                )}
              </span>
            </div>
            {imgWeightPct !== null && (
              <div className="meta-item">
                <span className="meta-item-label">Trọng số hợp nhất (Ảnh / Văn bản)</span>
                <span className="meta-item-value">
                  α = {imgWeightPct}% Ảnh • {txtWeightPct}% Văn bản
                </span>
              </div>
            )}
          </div>
        </div>
      )}

      {/* 5. Phân phối xác suất 9 lớp (Biểu đồ thanh) */}
      <div style={{ marginTop: '18px' }}>
        <div className="prob-section-title">
          📊 Phân phối xác suất dự đoán trên {result.top_k.length} lớp:
        </div>
        <div className="topk-list">
          {result.top_k.map((item, idx) => (
            <div key={item.label} className="topk-item">
              <div className="topk-meta">
                <span>
                  <strong>{idx + 1}.</strong> {item.name_vi || item.label}
                  <span style={{ fontSize: '11px', color: '#94a3b8', marginLeft: '6px' }}>
                    ({item.label})
                  </span>
                  <a className="disease-link small" href={`#/disease/${slugFor(item.label)}`}>
                    Tra cứu bệnh này →
                  </a>
                </span>
                <span style={{ color: idx === 0 ? '#15803d' : '#64748b' }}>
                  {item.percentage}%
                </span>
              </div>
              <div className="topk-bar-bg">
                <div
                  className="topk-bar-fill"
                  style={{
                    width: `${Math.max(item.percentage, 0.6)}%`,
                    background: idx === 0 ? '#15803d' : '#94a3b8',
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 6. Thông tin bệnh học đầy đủ: Nguyên nhân, triệu chứng, điều kiện phát sinh & phác đồ 4 giai đoạn */}
      {result.disease_info && (
        <div className="advice-box">
          <div className="advice-header-row">
            <div className="advice-title">
              🌾 Thông tin bệnh học & Hướng dẫn phòng trừ: {result.name_vi}
            </div>
            <a className="advice-detail-btn" href={`#/disease/${diseaseSlug}`}>
              Mở trang tra cứu chuyên sâu →
            </a>
          </div>

          <div className="result-info-grid">
            <div className="result-info-card">
              <div className="result-info-card-title">🦠 Nguyên nhân gây bệnh</div>
              <p>{result.disease_info.cause}</p>
              {causesList.length > 0 && (
                <ul className="result-mini-list">
                  {causesList.slice(0, 2).map((c) => (
                    <li key={c}>{c}</li>
                  ))}
                </ul>
              )}
            </div>

            <div className="result-info-card">
              <div className="result-info-card-title">🔍 Triệu chứng nhận biết</div>
              <p>{result.disease_info.symptoms}</p>
              {symptomsList.length > 0 && (
                <ul className="result-mini-list">
                  {symptomsList.slice(0, 2).map((s) => (
                    <li key={s}>{s}</li>
                  ))}
                </ul>
              )}
            </div>

            <div className="result-info-card">
              <div className="result-info-card-title">🌦️ Điều kiện phát sinh</div>
              {conditions.length > 0 ? (
                <ul className="result-mini-list">
                  {conditions.map((cond) => (
                    <li key={cond}>{cond}</li>
                  ))}
                </ul>
              ) : (
                <p>Theo dõi ẩm độ cao, sương mù và chế độ bón phân đạm trên đồng ruộng.</p>
              )}
            </div>

            <div className="result-info-card highlight">
              <div className="result-info-card-title">💊 Hướng xử lý ưu tiên</div>
              <p>{result.disease_info.treatment}</p>
            </div>
          </div>

          {/* Phác đồ phòng ngừa & xử lý theo từng giai đoạn sinh trưởng ngay trên kết quả chẩn đoán */}
          {stages.length > 0 && (
            <div className="result-stages-box">
              <div className="result-stages-header">
                <strong>🌱 Biện pháp phòng ngừa & xử lý theo từng giai đoạn sinh trưởng:</strong>
                <div className="result-stage-tabs" role="tablist">
                  {stages.map((st, sIdx) => (
                    <button
                      key={st.name}
                      type="button"
                      className={`result-stage-tab ${sIdx === safeStageIdx ? 'active' : ''}`}
                      onClick={() => setActiveStageIdx(sIdx)}
                    >
                      {sIdx + 1}. {st.name}
                    </button>
                  ))}
                </div>
              </div>

              {currentStage && (
                <div className="result-stage-panel">
                  <div className="result-stage-col">
                    <div className="stage-label prevent">✅ Biện pháp phòng ngừa ({currentStage.name})</div>
                    <ul className="disease-list">
                      {(currentStage.prevent || []).map((pItem) => (
                        <li key={pItem}>{pItem}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="result-stage-col">
                    <div className="stage-label treat">💊 Biện pháp xử lý khi phát hiện bệnh</div>
                    <ul className="disease-list">
                      {(currentStage.treat || []).map((tItem) => (
                        <li key={tItem}>{tItem}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
