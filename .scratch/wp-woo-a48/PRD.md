# PRD — Tích hợp Website WordPress / WooCommerce với Odoo 18 CRM (Tiêu chí A4.8)

## 1. Bối cảnh & Mục tiêu
Trong mô hình kinh doanh thương mại của **Cơ sở kinh doanh Trầm Hương Thanh Hằng** (`Nhóm 06` – Lớp `EC213.R12`), khách hàng đến từ hai nhu cầu trực tuyến chính trên kênh Website:
1. **Đăng ký nhận tư vấn trầm hương / quà biếu:** Khách điền thông tin liên hệ trên trang *Liên hệ*, dữ liệu cần đổ thẳng về phân hệ CRM của Odoo 18 dưới dạng đầu mối (`crm.lead`) có gắn nguồn chiến dịch `UTM`.
2. **Đặt mua trực tiếp sản phẩm niêm yết giá (mô phỏng):** Khách chọn các mã sản phẩm trầm hương tiêu biểu (`SP-...`) vào giỏ hàng WooCommerce và đặt mua theo hình thức thanh toán khi nhận hàng (`COD`); đơn hàng mới phải tự động kích hoạt Webhook đẩy dữ liệu về Odoo 18 để tạo/cập nhật khách hàng (`res.partner`) cùng cơ hội/đơn nháp tương ứng.

Gói công việc `.scratch/wp-woo-a48/` chia nhỏ toàn bộ hạng mục `A4.8` (và phần Chương 5 của báo cáo chính) thành **4 Issue độc lập, kiểm chứng được từng bước**.

## 2. Kiến trúc Kết nối Tổng thể
- **Storefront (`docker-compose.wp.yml`):** `WordPress` + `WooCommerce` + `MariaDB` chạy độc lập tại cổng `8080`, tuyệt đối không chỉnh sửa hay ảnh hưởng tới `docker-compose.yml` của hệ thống Odoo 18 đang chạy.
- **Core CRM (`docker-compose.yml` hiện hữu):** `Odoo 18 Community` + `PostgreSQL 16` (`crm_thanhhang`), công khai qua Cloudflare Named Tunnel tại `https://odoo.tramhuongthanhhang.me`.
- **Luồng tích hợp 1 (Lead Form `<iframe>`):** Trang WordPress `/lien-he` nhúng `<iframe src="https://odoo.tramhuongthanhhang.me/lead-form-wp">` (trang Odoo ẩn Header/Footer, cho phép framing) -> sinh trực tiếp bản ghi `crm.lead` kèm nguồn `UTM`.
- **Luồng tích hợp 2 (WooCommerce Webhook `Order created`):** Khi khách hoàn tất đơn `COD` trên WooCommerce -> WooCommerce bắn HTTP `POST` JSON tới endpoint Webhook trên Odoo 18 -> cập nhật `res.partner` và sinh bản ghi giao dịch trên Odoo 18 kèm nhật ký `Webhook Logs`.

## 3. Ràng buộc Bắt buộc (Guardrails)
- Tuân thủ toàn bộ quy tắc trong `CONTEXT.md`, `DESIGN.md` và `.agent/skills/uit-crm-style/SKILL.md`.
- Chỉ đọc `READ-ONLY` từ `crm_thanhhang` khi lấy danh mục 6 SKU mẫu sang WooCommerce; không sửa 36 SKU, 18 khách hàng hay 21 cơ hội gốc.
- Mọi đơn giá hiển thị trên WooCommerce phải có chú thích rõ là **giá giả định mô phỏng phục vụ đồ án**.
- Không tích hợp cổng thanh toán tự động bên thứ ba hay API hãng giao vận bên thứ ba; chỉ dùng duy nhất phương thức `COD` bằng đồng `VND`.
- Dữ liệu kiểm thử E2E mang tiền tố `[DEMO-A48]` để phân biệt rõ ràng với dữ liệu chuẩn.

## 4. Danh sách Issues Thực thi Tuần tự
| Thứ tự | File Issue | Mục tiêu bàn giao chính |
| :---: | :--- | :--- |
| `01` | `issues/01-wp-woo-docker-setup.md` | Dựng `docker-compose.wp.yml` (WP + MariaDB cổng `8080`), cấu hình WooCommerce `VND` + `COD`, nạp 6 SKU tiêu biểu đọc `READ-ONLY` từ `crm_thanhhang`. |
| `02` | `issues/02-wp-ui-from-figma.md` | Thiết kế 3 màn hình trên Figma qua Figma MCP theo `DESIGN.md` và hiện thực giao diện WordPress 3 mục (*Trang chủ – Sản phẩm – Liên hệ*) + Giỏ hàng khớp Frame Figma. |
| `03` | `issues/03-odoo-leadform-iframe-and-woo-webhook.md` | Mở trang `/lead-form-wp` ẩn Header/Footer, gỡ chặn `X-Frame-Options` để nhúng `<iframe>` vào WordPress; cấu hình Webhook Odoo 18 hứng sự kiện `Order created` từ WooCommerce. |
| `04` | `issues/04-e2e-verify-and-chapter5.md` | Chạy kiểm thử E2E 1 Lead `<iframe>` + 1 đơn `COD` (`[DEMO-A48]`), chụp bộ ảnh vào `output_baocao/screenshots/chuong5/`, viết Chương 5 chuẩn `uit-crm-style` và xuất lại `output_baocao/Report - Nhóm 06.docx`. |
