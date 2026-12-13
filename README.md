# FetoHolo server (bản thử)

## Chạy
1. Cài Python 3.10+ rồi: `pip install -r requirements.txt`
2. `uvicorn server:app --reload`
3. Mở http://localhost:8000

Người đăng ký đầu tiên tự thành admin (xóa được mọi ca). Dữ liệu nằm trong `fetoholo.db` và thư mục `uploads/`.

## API
- POST /api/register, /api/login  -> {token, name}
- GET /api/cases   (ai cũng xem được)
- POST /api/cases  (cần đăng nhập; form: title, week 8-40, note, model .glb/.stl/.obj tối đa 30MB)
- GET /api/cases/{id}/model
- DELETE /api/cases/{id}  (tác giả hoặc admin)

## CHƯA LÀM (cố ý)
Ẩn danh dữ liệu, duyệt ca, xác minh bác sĩ, giới hạn tần suất, HTTPS.
Vì vậy KHÔNG đưa dữ liệu bệnh nhân thật lên và KHÔNG mở ra internet công khai.

# please dont be so rude w me Im just a newbie :D w the help of Claude
