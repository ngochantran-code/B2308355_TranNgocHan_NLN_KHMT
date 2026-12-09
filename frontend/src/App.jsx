import React, { useState, useEffect } from 'react';
import HomePage from './pages/HomePage';
import DiagnosePage from './pages/DiagnosePage';
import DiseasePage from './pages/DiseasePage';
import apiService from './services/api';

// Định tuyến đơn giản theo hash: #/  #/diagnose  #/disease/<slug>
const readRoute = () => window.location.hash.replace(/^#/, '') || '/';

export default function App() {
  const [route, setRoute] = useState(readRoute());
  const [selectedImage, setSelectedImage] = useState(null);
  const [symptomText, setSymptomText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);
  const [backendHealth, setBackendHealth] = useState({ online: false, checking: true });

  useEffect(() => {
    const onHashChange = () => {
      setRoute(readRoute());
      window.scrollTo({ top: 0 });
    };
    window.addEventListener('hashchange', onHashChange);
    return () => window.removeEventListener('hashchange', onHashChange);
  }, []);

  useEffect(() => {
    // Check backend connection on mount
    apiService.getHealth()
      .then((data) => {
        setBackendHealth({ online: true, checking: false, ...data });
      })
      .catch(() => {
        setBackendHealth({ online: false, checking: false });
      });
  }, []);

  const handlePredict = async (e) => {
    e.preventDefault();
    if (!selectedImage && !symptomText.trim()) {
      setError('Vui lòng tải lên ảnh lá lúa hoặc nhập mô tả triệu chứng bệnh trước khi chẩn đoán.');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await apiService.predict({
        image: selectedImage,
        text: symptomText,
        strategy: 'auto',
        topK: 9,
      });
      setResult(data);
    } catch (err) {
      console.error(err);
      const detail = err.response?.data?.detail || err.message || 'Có lỗi xảy ra khi kết nối máy chủ.';
      setError(detail);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setSelectedImage(null);
    setSymptomText('');
    setResult(null);
    setError(null);
  };

  let page;
  if (route.startsWith('/disease/')) {
    page = <DiseasePage slug={route.replace('/disease/', '')} />;
  } else if (route === '/diagnose') {
    page = (
      <DiagnosePage
        selectedImage={selectedImage}
        onImageChange={setSelectedImage}
        symptomText={symptomText}
        onTextChange={setSymptomText}
        loading={loading}
        error={error}
        result={result}
        onPredict={handlePredict}
        onReset={handleReset}
      />
    );
  } else {
    page = <HomePage />;
  }

  const activeNav = route === '/diagnose' ? 'diagnose' : route === '/' ? 'home' : '';

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <a className="logo-section" href="#/" style={{ textDecoration: 'none' }}>
          <img src="/logo.jpg" alt="RiceSense Logo" className="logo-image" />
          <div className="title-section">
            <h1>RiceSense</h1>
            <p>Phát hiện bệnh lá lúa &bull; Phân loại thông minh</p>
          </div>
        </a>

        <div className={`status-pill ${backendHealth.online ? 'online' : ''}`}>
          <span className="status-dot" />
          <span>
            {backendHealth.checking
              ? 'Đang kết nối...'
              : backendHealth.online
              ? 'Hệ thống sẵn sàng'
              : 'Máy chủ ngoại tuyến'}
          </span>
        </div>
      </header>

      <nav className="main-nav">
        <a href="#/" className={activeNav === 'home' ? 'active' : ''}>Trang chủ</a>
        <a href="#/diagnose" className={activeNav === 'diagnose' ? 'active' : ''}>Chẩn đoán</a>
      </nav>

      {page}

      {/* Footer */}
      <footer className="app-footer">
        <p>
          RiceDiseaseApp &bull; Hệ thống phân loại bệnh hại lúa đa phương thức
          (EfficientNet-B0 &amp; Calibrated LinearSVC + Late Fusion)
        </p>
      </footer>
    </div>
  );
}
