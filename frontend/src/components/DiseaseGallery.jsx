import React, { useEffect, useState } from 'react';

export default function DiseaseGallery({
  images = [],
  max = 3,
  size = 'small',
  interactive = false,
  initialLightboxIndex = null,
  onCloseExternal = null,
}) {
  const [activeIndex, setActiveIndex] = useState(initialLightboxIndex);
  const shown = images.slice(0, max);
  const remaining = Math.max(0, images.length - shown.length);

  useEffect(() => {
    if (initialLightboxIndex !== null && initialLightboxIndex !== undefined) {
      setActiveIndex(initialLightboxIndex);
    }
  }, [initialLightboxIndex]);

  useEffect(() => {
    if (activeIndex === null || activeIndex === undefined) return undefined;
    const handleKeyDown = (e) => {
      if (e.key === 'Escape') {
        setActiveIndex(null);
        if (onCloseExternal) onCloseExternal();
      } else if (e.key === 'ArrowRight') {
        setActiveIndex((prev) => (prev + 1) % images.length);
      } else if (e.key === 'ArrowLeft') {
        setActiveIndex((prev) => (prev - 1 + images.length) % images.length);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [activeIndex, images.length, onCloseExternal]);

  const closeLightbox = () => {
    setActiveIndex(null);
    if (onCloseExternal) onCloseExternal();
  };

  if (shown.length === 0) {
    return (
      <div className={`gallery-empty ${size}`}>
        <span>Chưa có ảnh minh họa</span>
      </div>
    );
  }

  // Bố cục Bento sinh động cho thẻ bệnh trên Trang chủ (1 ảnh chính lớn + 2 ảnh phụ xếp dọc)
  if (size === 'small') {
    const cover = shown[0];
    const sideThumbs = shown.slice(1, 3);

    return (
      <div className={`gallery-bento ${sideThumbs.length === 0 ? 'single' : ''}`}>
        <div className="gallery-bento-main">
          <img src={cover.src} alt={cover.caption || 'Ảnh minh họa bệnh lúa'} loading="lazy" />
          <span className="gallery-count-badge">📷 {images.length} ảnh</span>
        </div>

        {sideThumbs.length > 0 && (
          <div className="gallery-bento-side">
            {sideThumbs.map((img, idx) => {
              const isLastThumb = idx === sideThumbs.length - 1 && remaining > 0;
              return (
                <div className="gallery-bento-sub" key={img.src}>
                  <img src={img.src} alt={img.caption || 'Ảnh triệu chứng'} loading="lazy" />
                  {isLastThumb && <div className="gallery-more-overlay">+{remaining}</div>}
                </div>
              );
            })}
          </div>
        )}
      </div>
    );
  }

  // Bố cục lưới lớn sắc nét cho thẻ mở rộng & Trang chi tiết bệnh (hỗ trợ Lightbox phóng to)
  return (
    <>
      <div className={`gallery large ${interactive ? 'interactive' : ''}`}>
        {shown.map((img, idx) => (
          <figure
            key={img.src}
            className="gallery-figure"
            onClick={interactive ? () => setActiveIndex(idx) : undefined}
          >
            <div className="gallery-img-wrap">
              <img src={img.src} alt={img.caption} loading="lazy" />
              {interactive && <span className="gallery-zoom-hint">🔍 Phóng to</span>}
            </div>
            {img.caption && <figcaption>{img.caption}</figcaption>}
          </figure>
        ))}
      </div>

      {interactive && activeIndex !== null && activeIndex !== undefined && images[activeIndex] && (
        <div className="lightbox-backdrop" onClick={closeLightbox} role="dialog" aria-modal="true">
          <div className="lightbox-content" onClick={(e) => e.stopPropagation()}>
            <button
              type="button"
              className="lightbox-close"
              onClick={closeLightbox}
              aria-label="Đóng cửa sổ xem ảnh"
            >
              ✕
            </button>

            <div className="lightbox-stage">
              {images.length > 1 && (
                <button
                  type="button"
                  className="lightbox-nav prev"
                  onClick={() => setActiveIndex((activeIndex - 1 + images.length) % images.length)}
                  aria-label="Ảnh trước"
                >
                  ‹
                </button>
              )}

              <img
                src={images[activeIndex].src}
                alt={images[activeIndex].caption}
                className="lightbox-main-img"
              />

              {images.length > 1 && (
                <button
                  type="button"
                  className="lightbox-nav next"
                  onClick={() => setActiveIndex((activeIndex + 1) % images.length)}
                  aria-label="Ảnh tiếp theo"
                >
                  ›
                </button>
              )}
            </div>

            <div className="lightbox-caption-bar">
              <span className="lightbox-counter">
                Ảnh {activeIndex + 1} / {images.length}
              </span>
              <p className="lightbox-caption-text">{images[activeIndex].caption}</p>
            </div>

            {images.length > 1 && (
              <div className="lightbox-filmstrip">
                {images.map((thumb, tIdx) => (
                  <button
                    type="button"
                    key={thumb.src}
                    className={`lightbox-thumb ${tIdx === activeIndex ? 'active' : ''}`}
                    onClick={() => setActiveIndex(tIdx)}
                  >
                    <img src={thumb.src} alt={thumb.caption} />
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </>
  );
}
