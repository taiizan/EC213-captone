# Handoff — Nhóm 06 (Trầm Hương Thanh Hằng)

## 1. Đã hoàn tất trong phiên mới nhất
- **Giải quyết thắc mắc Odoo `Fetchmail Service` (`Fetched 0 email(s)` khi mail đã đọc):**
  - Xác nhận cơ chế chuẩn của Odoo 18 `fetchmail.server` dùng cờ IMAP `UNSEEN` (chỉ quét thư **Chưa đọc**) để chống lặp Lead và tránh hút nhầm thư cá nhân cũ vào CRM; giữ nguyên hành vi an toàn này trên hệ thống.
  - Hướng dẫn thao tác 2 giây cho bạn **Nguyễn Chí Hiếu (`24520499`)**: mở lại thư của Hiếu trong `24521546@gm.uit.edu.vn` -> bấm **Mark as unread (Đánh dấu chưa đọc)** -> quay lại Odoo bấm **Fetch Now** (hoặc chờ cron 5 phút) là tự tạo Lead `24520499` như `Lead #115`.
- **Xây dựng & tích hợp trang `"Tư vấn Ngũ Hành"` (`/tu-van-ngu-hanh/`) lên WordPress:**
  - Tạo tác phẩm đĩa Ngũ Hành sơn mài dát vàng `1024x1024` tại `wp-theme/th-storefront-child/assets/images/ngu-hanh-mandala.png`.
  - Tạo giao diện & logic tương tác tại `wp-theme/th-storefront-child/page-tu-van-ngu-hanh.php`, `wp-theme/th-storefront-child/assets/css/th-ngu-hanh.css`, `wp-theme/th-storefront-child/assets/js/th-ngu-hanh.js`:
    - Bàn xoay GSAP 3 theo quy luật Tương Sinh (`Thủy → Mộc → Hỏa → Thổ → Kim`) kèm nhãn giữ thẳng đứng `0°` và hiệu ứng khói trầm `<canvas>`.
    - Tra cứu **Nạp Âm Lục Thập Hoa Giáp** 60 năm từ năm sinh dương lịch (VD: `1995` → `Ất Hợi · Sơn Đầu Hỏa · Mệnh Hỏa`).
    - Lọc theo bản mệnh, ngân sách, mục đích trên toàn bộ **36 sản phẩm WooCommerce** thật + nút **Thêm vào giỏ** AJAX (`/?wc-ajax=add_to_cart`).
    - Biểu mẫu tư vấn gửi qua AJAX proxy `th_nguhanh_lead` (`wp-theme/th-storefront-child/functions.php`) tới option `th_odoo_wp_webhook_url` (`https://odoo.tramhuongthanhhang.me`), ẩn hoàn toàn UUID khỏi mã nguồn trình duyệt.
  - Gắn mục menu **Tư vấn Ngũ Hành** trên cả thanh danh mục desktop & mobile trong `wp-theme/th-storefront-child/header.php`, xuất bản Page ID `101` tại `http://localhost:8080/tu-van-ngu-hanh/`.
  - Kiểm chứng Playwright (`msedge`) & `verify_all_chang5.py`: HTTP `200`, `0` lỗi console/JS, `0` ảnh vỡ (`1024x1024`, `catalogLen=36`), kiểm tra trực quan ảnh `.scratch/chang5/preview_ngu_hanh_desktop.png` & `.scratch/chang5/preview_ngu_hanh_results.png` đạt chuẩn, cổng `verify_all_chang5.py` thoát mã `0` (`45` PNGs, `[PASS 1/5]`..`[PASS 5/5]`, `A9 + A8c = 0` lỗi).

## 2. Toàn bộ phần ĐÃ XONG trước đó (Đã kiểm chứng)
- **Hệ thống Odoo 18 Community (`crm_thanhhang`) + WooCommerce (`36` SKU) + n8n + Telegram + AI Agent Gemini.**
- **Chuẩn hóa `A3a + A3b` (`Lead #115`, `mail.message #716` trên `#50`), `res.company` (`#8F1D18` / `#C89B3C`), 6 `mail.template` ngữ cảnh Cửa hàng 64 Cộng Hòa (`0` chữ `Showroom`), nắn 3 lỗi thẩm mỹ trong Báo cáo & chụp lại `Hình 41`, `Hình 12`.**
- **Bộ file nộp tại `output_nopbai/` & `output_baocao/`:** `Nhom06_Report.docx` (`6,548,241` bytes), `Nhom06_Report.pdf` (`3,967,107` bytes, `50` trang), `Nhom06_QuyTrinh_TuVanBanHang.bpmn` (`17,626` bytes), `Nhom06_ThanhVien.xlsx` (`6,657` bytes), `Nhom06_DoAnCRM.zip` (`9,912,559` bytes).

## 3. Những việc CHƯA XONG / ĐỂ SAU / CẦN CẢI TIẾN
1. **4 ảnh Postman kèm phần JSON Response (`Hình 23–26`, ĐỂ SAU):** Hiện vẫn đang dùng 4 ảnh Postman Web thật bạn đã chụp (cần kéo thanh ngăn giữa lên hoặc chụp lại khi không bị Cloudflare chặn để hiện rõ JSON Response, hoặc mở rõ Response khi quay video `B11`). Nếu thay ảnh mới, chạy lại `.scratch/chang5/build_nhom06_report.py`, xuất PDF qua Word COM và nén lại `.zip`.
2. **Hoàn tất Phần Cá nhân `C1–C8` cho cả 4 thành viên (`30%` điểm mỗi SV):** Riêng bước `C2b` của Hiếu (`24520499`): đánh dấu chưa đọc email cũ trong `24521546@gm.uit.edu.vn` để Odoo fetch, kiểm tra các bạn còn lại hoàn tất `C1–C8` rồi chạy `.scratch/chang3/audit_c1_c8_selfcheck.py` + `verify_all_chang5.py` kiểm tra `A9 + A8c`.
3. **Thêm tài khoản Admin cho Giảng viên (`Văn Đức Sơn Hà`, `-0,5đ` nếu thiếu):** Ngay khi có email chính thức của thầy.
4. **Quay Video demo `B11` (`<= 15` phút) & đóng gói nộp LMS:** Dán link video thay `[DIEN_LINK_VIDEO_B11_NHOM06]` ở trang bìa `Nhom06_Report.docx`, xuất PDF Word COM và cập nhật `Nhom06_DoAnCRM.zip`.
5. **Điểm có thể cải tiến thêm về sau (tùy chọn nâng cao):**
   - Bổ sung đoạn ngắn giới thiệu trang `/tu-van-ngu-hanh/` (và ảnh chụp thực tế) vào Báo cáo / Video `B11` như điểm nhấn trải nghiệm khách hàng.
   - Chạy kiểm thử gửi thật 1 form trên `/tu-van-ngu-hanh/` và kiểm tra mobile responsive `< 620px` trước khi quay video `B11` (lưu ý xóa lead test sau khi thử).
