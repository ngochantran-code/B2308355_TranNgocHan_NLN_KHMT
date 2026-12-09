import React from 'react';
import ImageUpload from '../components/ImageUpload';
import SymptomInput from '../components/SymptomInput';
import PredictionResult from '../components/PredictionResult';

export default function DiagnosePage({
  selectedImage,
  onImageChange,
  symptomText,
  onTextChange,
  loading,
  error,
  result,
  onPredict,
  onReset,
}) {
  return (
    <div>
      {error && (
        <div className="alert-error">
          ⚠️ <strong>Lỗi:</strong> {error}
        </div>
      )}

      <form onSubmit={onPredict}>
        <div className="main-grid">
          <ImageUpload
            selectedImage={selectedImage}
            onImageChange={onImageChange}
            onImageClear={() => onImageChange(null)}
          />
          <SymptomInput
            symptomText={symptomText}
            onTextChange={onTextChange}
            onTextClear={() => onTextChange('')}
          />
        </div>

        <div className="action-buttons">
          <button
            type="submit"
            className="btn-primary"
            disabled={loading || (!selectedImage && !symptomText.trim())}
          >
            {loading ? (
              <>
                <span className="spinner" />
                <span>Đang phân tích dữ liệu...</span>
              </>
            ) : (
              <>
                <span>Bắt đầu Chẩn đoán Bệnh</span>
              </>
            )}
          </button>

          <button type="button" className="btn-secondary" onClick={onReset} disabled={loading}>
            Làm mới
          </button>
        </div>
      </form>

      {result && <PredictionResult result={result} />}
    </div>
  );
}
