# FetoHolo

Trình xem 3D thai nhi dạng hologram, mã nguồn mở, dành cho bác sĩ và sinh viên y học, dạy và học về sự phát triển của thai nhi theo tuần.



## Tính năng
- Xem mô hình thai nhi 3D từ tuần 8 đến tuần 40, xoay và phóng to như PyMOL
- Kéo thanh tuần thai để xem kích thước, cân nặng, nhịp tim thai tham khảo
- Bật/tắt từng lớp: da, xương, tim, dây rốn
- Hai chế độ hiển thị: màu da thật hoặc hologram
- Tải mô hình 3D dựng từ siêu âm (.glb, .stl, .obj), xử lý ngay trên máy người dùng
- Đăng và xem ca lâm sàng, kèm mô hình 3D

## Trạng thái dự án
Đang phát triển, **chưa dùng cho dữ liệu bệnh nhân thật**.
Mô hình hiện tại chỉ mang tính minh họa, số liệu là xấp xỉ trung bình quần thể, **không dùng để chẩn đoán**.

## Chạy thử trên máy
```
pip install -r requirements.txt
uvicorn server:app --reload
```
Mở http://localhost:8000. Người đăng ký đầu tiên tự thành admin.

## Chưa làm
Ẩn danh dữ liệu, duyệt ca lâm sàng, xác minh bác sĩ, giới hạn spam, HTTPS.

## Đóng góp
Bác sĩ, sinh viên y, họa sĩ 3D và lập trình viên đều được hoan nghênh. Mở Issue hoặc gửi Pull Request.

## Giấy phép
Xem file LICENSE.

## Maybe one day you and me can help every children in the world 
