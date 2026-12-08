# Issue 03 — Nhúng Odoo 18 Lead Form `<iframe>` & Kết nối Webhook Đơn hàng WooCommerce

## 1. Mục tiêu
Hoàn thiện hai đường truyền tích hợp kỹ thuật giữa WordPress (`localhost:8080`) và Odoo 18 Community (`https://odoo.tramhuongthanhhang.me`):
1. Trang biểu mẫu `/lead-form-wp` trên Odoo 18 ẩn Header/Footer và cho phép nhúng qua `<iframe>` liền mạch trong card trắng `#FFFFFF` của trang *Trang chủ* / *Liên hệ* WordPress để thu thập `crm.lead` kèm tham số `UTM`.
2. Webhook tự động đẩy sự kiện `Order created` từ WooCommerce sang Odoo 18 để đối chiếu/tạo khách hàng (`res.partner`) và ghi nhận cơ hội / đơn hàng nháp kèm nhật ký `Webhook Logs`.

## 2. Tài liệu Tham chiếu
- `TASK.md` (Mục 3.4 & 3.5 — chuẩn cú pháp Odoo 18 Community, bảo vệ DB `crm_thanhhang`, HTTP Controller & `Automation Rules`).
- `.agent/skills/uit-crm-style/SKILL.md` (Trục 2 & Trục 3 — yêu cầu bắt buộc 2 vế tích hợp ở Chương 5 và `Log Calls` cho Webhook).
- `DESIGN.md` v3.0.0 (Mục 4.5 — đặc tả giao diện Light Mode đồng bộ khung nhúng `<iframe>`) và bộ mẫu tại `.scratch/wp-woo-a48/theme-v3/`.

## 3. Điều kiện An toàn Trước Khi Triển khai Lên Odoo 18
- Nhắc người dùng xác nhận đã có bản sao lưu (`.zip`) của DB `crm_thanhhang` trước khi chép code từ `.scratch/wp-woo-a48/theme-v3/` vào `addons/`, cài/cập nhật module và khởi động lại container `web`.

## 4. Các Bước Thực hiện Chi tiết
1. **Xây dựng Trang `/lead-form-wp` Nhúng `<iframe>` trên Odoo 18:**
   - Tạo route/template QWeb công khai `/lead-form-wp` trên Odoo 18 ẩn hoàn toàn Header và Footer mặc định của Odoo Website (`t-set="no_header" t-value="True"`, `t-set="no_footer" t-value="True"`).
   - Thiết kế biểu mẫu từ mẫu `.scratch/wp-woo-a48/theme-v3/lead-form-wp-template.xml` gồm: Họ và tên, Số điện thoại, Email, Nhóm sản phẩm quan tâm (`7` nhóm trầm hương), Nội dung tư vấn, cùng các trường ẩn bắt tham số `utm_source`, `utm_medium`, `utm_campaign`.
   - Áp stylesheet `.scratch/wp-woo-a48/theme-v3/lead-form-wp.css` đồng bộ `DESIGN.md` v3.0.0: nền `#FFFFFF` (hoặc `transparent`), chữ `#1F1916`, ô nhập liệu nền `#FAFAF7` viền `1px solid #8C827A` (focus `1.5px solid #2C211D` + halo `rgba(44, 33, 29, 0.12)`), cao `48px`, `font-size: 16px`, bo góc `8px`, nút gửi `#2C211D` chữ `#FFFFFF` — tiệp hoàn toàn vào card trắng trên WordPress mà không lộ đường cắt hay viền kép.
   - Gỡ bỏ hoặc ghi đè header `X-Frame-Options` trên response của route `/lead-form-wp` (và cấu hình `Content-Security-Policy: frame-ancestors` phù hợp) để trình duyệt không chặn `<iframe>` khác nguồn.
   - Gắn thẻ `<iframe src="https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_contact">` vào khối tư vấn trên WordPress.
2. **Cấu hình Webhook Hứng Đơn hàng `Order created` từ WooCommerce:**
   - Trên Odoo 18, thiết lập endpoint nhận dữ liệu đơn hàng kết hợp `Automation Rules` (`base_automation`, Trigger `On webhook`, bật `Log Calls`) và/hoặc HTTP Controller `POST /api/th/webhook/woo-order` trong `addons/th_crm_social_webhook` (kiểm tra khóa bí mật từ biến `TH_WEBHOOK_TOKEN`, tuyệt đối không hardcode token).
   - Xử lý nghiệp vụ khi nhận payload `Order created` từ WooCommerce: chuẩn hóa SĐT/Email để tìm hoặc tạo mới `res.partner`, sau đó tạo bản ghi `crm.lead` (hoặc `sale.order` nháp) liệt kê rõ mã đơn WooCommerce, danh sách SKU `SP-...`, tổng tiền `VND` và phương thức `COD`.
   - Trong `WooCommerce -> Cài đặt -> Nâng cao -> Webhooks`, tạo Webhook trạng thái `Hoạt động`, Chủ đề `Order created` (`order.created`), URL nhận trỏ về `https://odoo.tramhuongthanhhang.me/...` qua Cloudflare Tunnel.

## 5. Tiêu chí Nghiệm thu (Acceptance Criteria)
- [ ] Mở trang *Liên hệ* trên WordPress hiển thị trọn vẹn biểu mẫu `/lead-form-wp` bên trong `<iframe>`, nền `#FFFFFF` hòa nhập liền mạch, không xuất hiện Header/Footer của Odoo, không bị lỗi chặn `X-Frame-Options`.
- [ ] `docker compose logs --tail=100 web` của Odoo 18 sạch lỗi `Traceback` / `500`.
- [ ] Webhook `Order created` trên WooCommerce kết nối thành công tới URL HTTPS của Odoo 18, trả về HTTP `200 OK` và lưu lại bản ghi trong `Webhook Logs` (`Log Calls`).
