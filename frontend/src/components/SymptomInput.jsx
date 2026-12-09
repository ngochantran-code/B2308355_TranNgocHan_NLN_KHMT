import React from 'react';

const SUGGESTED_SYMPTOMS = [
  {
    label: 'Đốm nâu nhỏ rải rác',
    text: 'Lá có nhiều đốm tròn nhỏ màu nâu sẫm, một số có tâm nhạt màu viền đậm.',
  },
  {
    label: 'Cháy rìa / bạc lá',
    text: 'Vết bệnh bắt đầu từ bìa lá rồi lan dần dọc theo mép phiến lá, màu vàng rơm gợn sóng.',
  },
  {
    label: 'Đạo ôn hình thoi',
    text: 'Vết bệnh hình mắt én hoặc hình thoi, tâm màu xám trắng viền nâu đậm.',
  },
  {
    label: 'Vết vằn da hổ ở bẹ',
    text: 'Các vết đốm loang lổ hình da hổ màu xám xanh hoặc lục xám viền nâu xuất hiện ở các bẹ lá sát mặt nước.',
  },
  {
    label: 'Khối phấn than vàng',
    text: 'Hạt lúa biến dạng thành khối phấn tròn màu vàng cam, bao phủ bề mặt hạt.',
  },
  {
    label: 'Lúa khỏe mạnh',
    text: 'Lá lúa có màu xanh tươi sáng đều màu, không có đốm nấm hay vệt bệnh tổn thương nào.',
  },
];

export default function SymptomInput({ symptomText, onTextChange, onTextClear }) {
  const handleTagClick = (tagText) => {
    onTextChange(tagText);
  };

  return (
    <div className="card">
      <div className="card-title">
        <span>📝</span>
        <span>Mô tả triệu chứng bệnh</span>
      </div>
      <p className="card-subtitle">
        Nhập mô tả biểu hiện vết bệnh trên lá, thân hoặc hạt lúa
      </p>

      <textarea
        className="symptom-textarea"
        placeholder="Ví dụ: Lá xuất hiện nhiều đốm nâu nhỏ rải rác, viền nâu đậm, chóp lá hơi khô vàng..."
        value={symptomText}
        onChange={(e) => onTextChange(e.target.value)}
      />

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '6px' }}>
        <span style={{ fontSize: '12px', color: '#94a3b8' }}>
          {symptomText.length} ký tự
        </span>
        {symptomText.length > 0 && (
          <button
            type="button"
            className="btn-remove"
            style={{ padding: '2px 8px', fontSize: '11px' }}
            onClick={onTextClear}
          >
            Xóa văn bản
          </button>
        )}
      </div>

      <div className="quick-tags">
        <span className="quick-tags-title">💡 Gợi ý triệu chứng nhanh:</span>
        <div className="tag-list">
          {SUGGESTED_SYMPTOMS.map((item, idx) => (
            <button
              key={idx}
              type="button"
              className="tag-btn"
              onClick={() => handleTagClick(item.text)}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
