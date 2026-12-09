import React from 'react';
import { DISCLAIMER } from '../data/diseases';

const FOUR_RIGHTS = [
  {
    title: '1. Đúng thuốc',
    desc: 'Chọn đúng hoạt chất đặc trị tác nhân gây bệnh (phân biệt rõ thuốc trừ nấm và thuốc trừ vi khuẩn), ưu tiên thuốc sinh học ít độc.',
  },
  {
    title: '2. Đúng lúc',
    desc: 'Phun vào thời điểm mầm bệnh mẫn cảm nhất (mới chớm chấm kim hoặc phun phòng trước trổ), trời râm mát, lá khô sương.',
  },
  {
    title: '3. Đúng nồng độ & liều lượng',
    desc: 'Pha đúng liều khuyến cáo trên nhãn và đảm bảo đủ lượng nước (400–500 lít/ha) để thuốc phủ đều tán lá, bẹ gốc.',
  },
  {
    title: '4. Đúng cách',
    desc: 'Chỉnh béc phun phù hợp vị trí bệnh (phun sương mịn phủ lá đòng với đạo ôn/than vàng; hạ thấp vòi vào gốc bẹ với khô vằn) và tuân thủ thời gian cách ly.',
  },
];

// Phần chi tiết bệnh dùng chung cho trang bệnh (đầy đủ) và thẻ mở rộng ở trang chủ (gọn).
export default function DiseaseDetails({ disease, compact = false }) {
  const meta = disease.meta || {};
  const differential = meta.differential || [];
  const activeIngredients = meta.active_ingredients || [];
  const scoutingTips = meta.scouting_tips || [];

  return (
    <div className="disease-details">
      {/* Bảng Chẩn đoán Phân biệt Trực diện (chỉ hiển thị đầy đủ trên trang chi tiết bệnh) */}
      {!compact && differential.length > 0 && (
        <div id="sec-differential" className="detail-block section-anchor">
          <div className="detail-title">⚖️ Bảng so sánh phân biệt với các bệnh dễ nhầm lẫn</div>
          <div className="diff-grid">
            {differential.map((cmp) => (
              <div className="diff-card" key={cmp.compare_slug}>
                <div className="diff-card-header">
                  <span>So sánh với: <strong>{cmp.compare_name}</strong></span>
                  <a className="disease-link" href={`#/disease/${cmp.compare_slug}`} style={{ marginTop: 0 }}>
                    Xem bệnh này →
                  </a>
                </div>
                <div className="diff-compare-cols">
                  <div className="diff-col current">
                    <div className="diff-col-tag">{disease.name_vi}</div>
                    <p>{cmp.this_trait}</p>
                  </div>
                  <div className="diff-col other">
                    <div className="diff-col-tag muted">{cmp.compare_name}</div>
                    <p>{cmp.other_trait}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Các thẻ Chuyên đề Sinh học & Quản lý chuyên sâu */}
      {disease.detail && disease.detail.length > 0 && (
        <div id="sec-mechanism" className="detail-block section-anchor">
          <div className="detail-title">🔬 Đặc điểm sinh học, cơ chế lây lan & lưu ý chuyên môn</div>
          <div className="detail-sections">
            {(compact ? disease.detail.slice(0, 4) : disease.detail).map((section) => (
              <div className="detail-section" key={section.title}>
                <strong>{section.title}</strong>
                <p>{section.text}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Nguyên nhân, Triệu chứng & Điều kiện phát sinh */}
      {disease.causes && disease.causes.length > 0 && (
        <div className="detail-block">
          <div className="detail-title">🦠 Nguyên nhân & nguồn phát sinh bệnh</div>
          <ul className="disease-list">
            {disease.causes.map((item) => <li key={item}>{item}</li>)}
          </ul>
        </div>
      )}

      <div className="disease-two-col">
        <div className="detail-block">
          <div className="detail-title">🔍 Triệu chứng nhận biết chi tiết</div>
          <ul className="disease-list">
            {(disease.symptoms || []).map((item) => <li key={item}>{item}</li>)}
          </ul>
        </div>
        <div className="detail-block">
          <div className="detail-title">🌦️ Điều kiện thời tiết & canh tác thuận lợi</div>
          <ul className="disease-list">
            {(disease.conditions || []).map((item) => <li key={item}>{item}</li>)}
          </ul>
        </div>
      </div>

      {/* Ngưỡng phòng trừ, Hoạt chất tham khảo & Quản lý dinh dưỡng IPM */}
      {!compact && (meta.economic_threshold || activeIngredients.length > 0 || meta.ipm_nutrition) && (
        <div id="sec-ipm" className="detail-block ipm-highlight-panel section-anchor">
          <div className="detail-title">🛡️ Ngưỡng xử lý, Dinh dưỡng IPM & Hoạt chất tham khảo</div>

          {meta.economic_threshold && (
            <div className="ipm-sub-box threshold">
              <strong>⏱️ Thời điểm & Ngưỡng kiểm tra xử lý ngoài đồng:</strong>
              <p>{meta.economic_threshold}</p>
            </div>
          )}

          {meta.ipm_nutrition && (
            <div className="ipm-sub-box nutrition">
              <strong>💧 Chế độ phân bón (N-P-K – Silic) & Quản lý nước:</strong>
              <p>{meta.ipm_nutrition}</p>
            </div>
          )}

          {activeIngredients.length > 0 && (
            <div className="ipm-sub-box ingredients">
              <strong>🧪 Các nhóm hoạt chất BVTV phổ biến thường dùng tham khảo:</strong>
              <div className="ingredient-pills">
                {activeIngredients.map((ing) => (
                  <span className="ingredient-pill" key={ing}>{ing}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Phác đồ 4 giai đoạn sinh trưởng */}
      <div id="sec-stages" className="detail-block section-anchor">
        <div className="detail-title">🌱 Phác đồ phòng ngừa và điều trị theo 4 giai đoạn sinh trưởng</div>
        <div className="stage-list">
          {(disease.stages || []).map((stage, index) => (
            <div className="stage-item" key={stage.name}>
              <div className="stage-name">
                <span className="stage-number">{index + 1}</span>
                {stage.name}
              </div>
              <div className="stage-columns">
                <div>
                  <div className="stage-label prevent">✅ Biện pháp phòng ngừa</div>
                  <ul className="disease-list">
                    {(stage.prevent || []).map((item) => <li key={item}>{item}</li>)}
                  </ul>
                </div>
                <div>
                  <div className="stage-label treat">💊 Xử lý khi xuất hiện bệnh</div>
                  <ul className="disease-list">
                    {(stage.treat || []).map((item) => <li key={item}>{item}</li>)}
                  </ul>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Hướng dẫn thăm đồng, lấy mẫu chụp ảnh AI & Nguyên tắc 4 đúng */}
      {!compact && (
        <div id="sec-scouting" className="detail-block section-anchor">
          {scoutingTips.length > 0 && (
            <div className="scouting-box">
              <div className="detail-title">🧭 Hướng dẫn thăm đồng thực tế & cách chụp ảnh gửi AI chuẩn xác</div>
              <ol className="scouting-steps">
                {scoutingTips.map((tip) => (
                  <li key={tip}>{tip}</li>
                ))}
              </ol>
            </div>
          )}

          <div className="four-rights-box">
            <div className="detail-title">⚠️ Nguyên tắc "4 Đúng" khi sử dụng thuốc bảo vệ thực vật</div>
            <div className="four-rights-grid">
              {FOUR_RIGHTS.map((r) => (
                <div className="four-right-item" key={r.title}>
                  <strong>{r.title}</strong>
                  <p>{r.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      <p className="disclaimer">{disease.disclaimer || DISCLAIMER}</p>
    </div>
  );
}
