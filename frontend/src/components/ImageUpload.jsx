import React, { useRef, useState } from 'react';

export default function ImageUpload({ selectedImage, onImageChange, onImageClear }) {
  const fileInputRef = useRef(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleFile = (file) => {
    if (!file) return;
    if (!file.type.startsWith('image/')) {
      alert('Vui lòng chọn tệp hình ảnh (.jpg, .jpeg, .png, .webp)');
      return;
    }
    onImageChange(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const previewUrl = selectedImage ? URL.createObjectURL(selectedImage) : null;

  return (
    <div className="card">
      <div className="card-title">
        <span>📸</span>
        <span>Hình ảnh lá lúa</span>
      </div>
      <p className="card-subtitle">
        Tải lên hình ảnh lá lúa cần chẩn đoán (định dạng JPG, PNG)
      </p>

      <input
        type="file"
        ref={fileInputRef}
        accept="image/*"
        style={{ display: 'none' }}
        onChange={(e) => handleFile(e.target.files[0])}
      />

      {!selectedImage ? (
        <div
          className={`upload-dropzone ${isDragging ? 'dragging' : ''}`}
          onClick={() => fileInputRef.current?.click()}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
        >
          <div style={{ fontSize: '40px', marginBottom: '8px' }}>🌱</div>
          <p style={{ fontWeight: 600, color: '#334155' }}>
            Kéo thả ảnh vào đây hoặc nhấp để chọn tệp
          </p>
          <p style={{ fontSize: '12px', color: '#94a3b8', marginTop: '4px' }}>
            Hỗ trợ JPG, JPEG, PNG, WEBP (Khuyến nghị 224x224px)
          </p>
        </div>
      ) : (
        <div className="preview-container">
          <img
            src={previewUrl}
            alt="Lá lúa xem trước"
            className="preview-image"
          />
          <div className="file-info">
            <span style={{ maxWidth: '200px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
              📄 {selectedImage.name} ({(selectedImage.size / 1024).toFixed(1)} KB)
            </span>
            <button
              type="button"
              className="btn-remove"
              onClick={(e) => {
                e.stopPropagation();
                onImageClear();
                if (fileInputRef.current) fileInputRef.current.value = '';
              }}
            >
              Gỡ ảnh
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
