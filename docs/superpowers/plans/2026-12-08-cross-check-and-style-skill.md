# Kế Hoạch Đối Chiếu 6 Tài Liệu Mẫu Nhóm 3, Tinh Chỉnh Chương 1–2–4 & Khóa Chuẩn 4 Trục (`TASK 4 → TASK 7`)

**Ngày lập:** 2026-12-08  
**Chế độ:** 100% Offline (0 trình duyệt, 0 API/HTTP tới Odoo, 0 chỉnh sửa CSDL `crm_thanhhang`)

## 1. Mục tiêu
1. **VIỆC 1:** Rà soát chéo Chương 1, 2, 4 của `output_baocao/Report - Nhóm 06.docx` với `Report-Nhom3.docx`, bổ sung khái niệm nền & tham số cấu hình còn thiếu và rút gọn các câu dài >35 chữ (giữ nguyên 100% 32 hình, 11 bảng và số liệu kiểm kê).
2. **VIỆC 2:** Đóng gói chuẩn 4 trục vào `.agent/skills/uit-crm-style/SKILL.md` và cập nhật `TASK.md` cho `TASK 4 → TASK 7`.
3. **VIỆC 3:** Bổ sung chế độ `--offline` vào `verify_task3.py`, dựng lại `Report - Nhóm 06.docx`, chạy `verify_task3.py --offline` & `verify_style_overhaul.py` xác nhận PASS 100%, in bảng tổng hợp đối chiếu trước khi dừng chờ duyệt sang `TASK 4`.

## 2. Chi tiết thực thi
- `output_baocao/scripts/ch1_overview.py` (1.4.1): nêu quy mô kho ứng dụng Odoo và gộp 5 phân hệ thành bullet 1 dòng `Tên phân hệ: Giải thích`.
- `output_baocao/scripts/ch2_setup.py`:
  - `2.2.1`: tách 4 mục `2.2.1.1 Docker và Docker Compose`, `2.2.1.2 Container là gì?`, `2.2.1.3 PostgreSQL 16`, `2.2.1.4 Chứng chỉ SSL/HTTPS và Cloudflare Named Tunnel` (kèm `proxy_mode` & `web.base.url`).
  - `2.3.3`: làm rõ thao tác bật Developer Mode ở Bước 1.
  - `2.4.3`: thêm câu mở đầu 3 lớp kiểm soát quyền (`Groups` → `Access Rights` → `Record Rules`).
  - `2.7`: thêm câu vai trò Sales Team và bullet `Accept Emails From`.
  - `2.8.1`, `2.8.2`, `2.9`: phân biệt `Lead` vs `Opportunity`, giải thích cơ chế đóng `Won`/`Lost`, và vai trò `Lost Reasons`.
- `output_baocao/scripts/ch4_reporting.py`: làm rõ `Measures` ở `4.1` và tách các câu dài ở `4.2–4.4` thành câu ngắn 16–25 chữ.
- `.agent/skills/uit-crm-style/SKILL.md` & `TASK.md`: khóa cứng 4 trục (Văn phong & Bố cục, Odoo 18 vs Odoo 19 API/Webhook 4 lớp ảnh, Bộ ảnh ăn điểm `TASK 4 → TASK 7`, Verification Gate).
- `output_baocao/scripts/verify_task3.py`: thêm cờ `--offline` kiểm tra `db_fingerprint` cục bộ trên `chuong4_audit.json`, 0 request mạng tới Odoo.
