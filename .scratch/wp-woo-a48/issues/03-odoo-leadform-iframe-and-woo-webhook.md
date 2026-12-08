# Issue 03 — Nhúng Odoo 18 Lead Form `<iframe>` & Kết nối Webhook Đơn hàng WooCommerce

## 1. Mục tiêu
Hoàn thiện hai đường truyền tích hợp kỹ thuật giữa WordPress (`localhost:8080`) và Odoo 18 Community (`https://odoo.tramhuongthanhhang.me`):
1. Trang biểu mẫu `/lead-form-wp` trên Odoo 18 ẩn Header/Footer và cho phép nhúng qua `<iframe>` ngay trong trang *Liên hệ* của WordPress để thu thập `crm.lead` kèm tham số `UTM`.
2. Webhook tự động đẩy sự kiện `Order created` từ WooCommerce sang Odoo 18 để đối chiếu/tạo khách hàng (`res.partner`) và ghi nhận cơ hội / đơn hàng nháp kèm nhật ký `Webhook Logs`.

## 2. Tài liệu Tham chiếu
- `TASK.md` (Mục 3.4 & 3.5 — chuẩn cú pháp Odoo 18 Community, bảo vệ DB `crm_thanhhang`, HTTP Controller & `Automation Rules`).
- `.agent/skills/uit-crm-style/SKILL.md` (Trục 2 & Trục 3 — yêu cầu bắt buộc 2 vế tích hợp ở Chương 5 và `Log Calls` cho Webhook).
- `DESIGN.md` (Mục 4.3 — đặc tả giao diện khung nhúng `<iframe>`).

## 3. Điều kiện An toàn Trước Khi Triển khai Lên Odoo 18
- Nhắc người dùng xác nhận đã có bản sao lưu (`.zip`) của DB `crm_thanhhang` trước khi cài/cập nhật module trong `addons/` và khởi động lại container `web`.

## 4. Các Bước Thực hiện Chi tiết
1. **Xây dựng Trang `/lead-form-wp` Nhúng `<iframe>` trên Odoo 18:**
   - Tạo route/template QWeb công khai `/lead-form-wp` trên Odoo 18 ẩn hoàn toàn Header và Footer mặc định của Odoo Website (`t- set no_header = True`, `t-set no_footer = True`).
   - Thiết kế biểu mẫu gồm các trường: Họ và tên, Số điện thoại, Email, Nhu cầu quan tâm (chọn nhóm sản phẩm trầm hương), Ghi chú tư vấn, cùng các trường ẩn bắt tham số `utm_source`, `utm_medium`, `utm_campaign`.
   - Áp style đồng bộ `DESIGN.md` (nền `#FFFFFF` / `#FAF6F0`, input bo góc `0.5rem`, nút gửi `#5C3A21`) để tiệp hoàn toàn vào thẻ chứa trên trang *Liên hệ* WordPress.
   - Gỡ bỏ hoặc ghi đè header `X-Frame-Options` trên response của route `/lead-form-wp` (và cấu hình `Content-Security-Policy: frame-ancestors` phù hợp) để trình duyệt không chặn `<iframe>` khác nguồn.
   - Gắn thẻ `<iframe src="https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_contact">` vào cột phải trang *Liên hệ* trên WordPress.
2. **Cấu hình Webhook Hứng Đơn hàng `Order created` từ WooCommerce:**
   - Trên Odoo 18, thiết lập endpoint nhận dữ liệu đơn hàng kết hợp `Automation Rules` (`base_automation`, Trigger `On webhook`, bật `Log Calls`) và/hoặc HTTP Controller `POST /api/th/webhook/woo-order` trong `addons/th_crm_social_webhook` (kiểm tra khóa bí mật từ biến `TH_WEBHOOK_TOKEN`, tuyệt đối không hardcode token).
   - Xử lý nghiệp vụ khi nhận payload `Order created` từ WooCommerce: chuẩn hóa SĐT/Email để tìm hoặc tạo mới `res.partner`, sau đó tạo bản ghi `crm.lead` (hoặc `sale.order` nháp) liệt kê rõ mã đơn WooCommerce, danh sách SKU `SP-...`, tổng tiền `VND` và phương thức `COD`.
   - Trong `WooCommerce -> Cài đặt -> Nâng cao -> Webhooks`, tạo Webhook trạng thái `Hoạt động`, Chủ đề `Order created` (`order.created`), URL nhận trỏ về `https://odoo.tramhuongthanhhang.me/...` qua Cloudflare Tunnel.

## 5. Tiêu chí Nghiệm thu (Acceptance Criteria)
- [ ] Mở trang *Liên hệ* trên WordPress hiển thị trọn vẹn biểu mẫu `/lead-form-wp` bên trong `<iframe>`, không xuất hiện Header/Footer của Odoo, không bị lỗi chặn `X-Frame-Options` trên Console trình duyệt.
- [ ] `docker compose logs --tail=100 web` của Odoo 18 sạch lỗi `Traceback` / `500`.
- [ ] Webhook `Order created` trên WooCommerce kết nối thành công tới URL HTTPS của Odoo 18, trả về HTTP `200 OK` và lưu lại bản ghi trong `Webhook Logs` (`Log Calls`).
