# Issue 04 — Kiểm thử E2E `[DEMO-A48]`, Chụp Minh chứng & Xuất Chương 5 Báo cáo Chính

## 1. Mục tiêu
Thực hiện kịch bản kiểm thử đầu-cuối (End-to-End) cho cả 2 luồng tích hợp WordPress/WooCommerce -> Odoo 18 CRM với tiền tố `[DEMO-A48]`, thu thập trọn bộ ảnh chụp màn hình chuẩn bảo mật vào `output_baocao/screenshots/chuong5/`, biên soạn Chương 5 theo đúng chuẩn học thuật `uit-crm-style` và biên dịch lại tệp `output_baocao/Report - Nhóm 06.docx`.

## 2. Kỹ năng & Tài liệu Bắt buộc Đọc Trước Khi Làm
- `.agent/skills/uit-crm-style/SKILL.md` (Khuôn mẫu A cho mục kỹ thuật Chương 5, checklist 2 vế tích hợp, cổng kiểm chứng XML & ảnh chụp).
- Kỹ năng `humanizer` (loại bỏ câu sáo rỗng "mùi AI", viết câu trực diện 15–25 chữ).
- `TASK.md` (Mục 1.4, 1.5, 2.TASK 6, 3.1 — luật lắp ghép 5 chương trong `build_report.py`).

## 3. Các Bước Thực hiện Chi tiết
1. **Kiểm thử E2E Luồng 1 — Lead Form `<iframe>` trên Trang Liên hệ:**
   - Truy cập trang *Liên hệ* trên WordPress ở độ phân giải trình duyệt `>= 1440x900`, nhập yêu cầu tư vấn với tên đầu mối mang tiền tố `[DEMO-A48]` và gửi biểu mẫu.
   - Kiểm tra trên Odoo 18 CRM (`https://odoo.tramhuongthanhhang.me`): xác nhận bản ghi `crm.lead` mới được tạo đúng thông tin khách, nhu cầu tư vấn và gắn đúng các trường `UTM` (`Source`, `Medium`).
2. **Kiểm thử E2E Luồng 2 — Đặt Đơn hàng `COD` trên WooCommerce:**
   - Từ trang *Sản phẩm* WordPress, thêm sản phẩm trầm hương (`SP-...`) vào giỏ, chuyển sang trang Thanh toán, điền thông tin người nhận có tiền tố `[DEMO-A48]`, chọn thanh toán `COD` và đặt hàng.
   - Kiểm tra cấu hình Webhook phía WooCommerce và màn hình Odoo 18: xác nhận Webhook trả mã `200 OK`, có log trong `Webhook Logs` (`Log Calls`), đồng thời tự động tạo/cập nhật `res.partner` và bản ghi cơ hội / đơn hàng trên Odoo 18.
3. **Chụp Ảnh Minh chứng & Che Thông tin Nhạy cảm (`output_baocao/screenshots/chuong5/`):**
   - Chụp đầy đủ các bước cấu hình và kết quả chạy thật của cả 2 luồng ở kích thước `>= 1440x900` (`> 10KB`, chờ tải xong hoàn toàn không còn chữ `Loading`).
   - Dùng `Pillow` che kín toàn bộ `Webhook URL secret`, `Token`, `API Key` hoặc mật khẩu xuất hiện trên ảnh trước khi lưu.
   - Dọn sạch các bản ghi thử nghiệm tạm trên hệ thống sau khi hoàn tất bộ ảnh minh chứng để giữ nguyên trạng dữ liệu chuẩn `crm_thanhhang`.
4. **Soạn Chương 5 & Build Lại `output_baocao/Report - Nhóm 06.docx`:**
   - Viết module `output_baocao/scripts/ch5_wordpress.py` theo đúng **Khuôn mẫu A** của `uit-crm-style` (`1–2` câu khái niệm -> `Bước 1`, `Bước 2` dùng dấu `->` -> gạch đầu dòng giải thích từng trường cấu hình -> chèn ảnh `Hình 5.X.` đánh số tự động qua `SEQ Hình`), trình bày trọn vẹn cả 2 phần: nhúng Lead Form WordPress và đồng bộ đơn hàng WooCommerce qua Webhook.
   - Cập nhật `output_baocao/scripts/build_report.py` nối Chương 5 vào đúng vị trí chương cuối (`CHƯƠNG 1 -> CHƯƠNG 5`) và xuất lại `output_baocao/Report - Nhóm 06.docx`.
   - Chạy script kiểm chứng XML tự động: kiểm tra `100%` font `Times New Roman`, `0` màu nền brochure, `w:updateFields w:val="true"`, `0` từ cấm Zero-Leak và `0` cụm từ sáo rỗng.

## 4. Tiêu chí Nghiệm thu (Acceptance Criteria)
- [ ] Thư mục `output_baocao/screenshots/chuong5/` có đủ ảnh minh chứng rõ nét (`>= 1440x900`, `> 10KB`) cho cả giao diện WordPress, cấu hình Webhook/Iframe và kết quả trên Odoo 18, đã che kín mọi khóa bí mật.
- [ ] Dữ liệu gốc trên `crm_thanhhang` (`36` SKU, `18` KH, `21` cơ hội, `7` báo giá) được bảo toàn nguyên vẹn.
- [ ] `output_baocao/Report - Nhóm 06.docx` biên dịch thành công đủ 5 chương, vượt qua 100% bài kiểm tra XML formatting và Zero-Leak (`0` lỗi).
