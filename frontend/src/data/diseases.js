// Tiện ích dùng chung cho dữ liệu bệnh hại lúa.
// Toàn bộ danh mục bệnh, triệu chứng, nguyên nhân, giai đoạn và ảnh minh họa
// hiện được lưu trong cơ sở dữ liệu SQLite ở backend (backend/data/ricesense.db)
// và truy xuất qua API /api/diseases.

export const DISCLAIMER =
  'Thông tin chỉ mang tính tham khảo. Tên thuốc, liều lượng và thời điểm phun cần theo hướng dẫn của cán bộ bảo vệ thực vật địa phương và nhãn thuốc đang được phép lưu hành.';

export const slugFor = (label) => String(label).toLowerCase().trim().replace(/\s+/g, '-');
