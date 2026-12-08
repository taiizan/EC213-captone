# Handoff — Trạng thái Dự án Nhóm 06 (Trầm Hương Thanh Hằng)

**Cập nhật:** 2026-12-08
**Phạm vi phiên vừa rồi:** Hoàn tất **Issue 03** (`03-odoo-leadform-iframe-and-woo-webhook.md`) — triển khai đủ **2 vế tích hợp kỹ thuật A4.8** giữa Storefront `WordPress + WooCommerce` (`http://localhost:8080`) và `Odoo 18 Community` (`https://odoo.tramhuongthanhhang.me`, DB `crm_thanhhang`), vượt qua kiểm chứng E2E thực tế bằng Browser Agent và bảo toàn 100% dữ liệu gốc (`36` SKU, `18` KH `KH-001`–`KH-018`, `21` cơ hội `[CH-001]`–`[CH-021]`, `7` đơn bán).

## 1. Các việc đã hoàn tất (Issue 01 + Issue 02 + Issue 03)
- **Sao lưu an toàn DB & `.gitignore`:**
  - Cập nhật `.gitignore` chặn `.scratch/backups/`, `*.dump`, `*.sql`, `*.zip`.
  - Xuất bản sao lưu cục bộ `.scratch/backups/crm_thanhhang_pre_issue03_20261208_171001.dump` (`11.8 MB`, đã xác nhận bị `git check-ignore` chặn).
- **Vế 1 — Module Odoo 18 `addons/th_crm_social_webhook/` (`18.0.1.0.0`, `LGPL-3`) & Trang `/lead-form-wp` nhúng `<iframe>`:**
  - Cài đặt thành công `th_crm_social_webhook` cùng phụ thuộc `base_automation` trên `crm_thanhhang` (`0` Traceback trong `docker compose logs --tail=100 web`).
  - Route công khai `GET /lead-form-wp` & `POST /lead-form-wp/submit` (`no_header=True`, `no_footer=True`, `no_copyright=True`, Light Mode `DESIGN.md` v3.0.0) dùng **Stateless HMAC-SHA256 Form Token** + Honeypot (miễn nhiễm chặn cookie bên thứ ba trong cross-site `<iframe>`).
  - Chỉ mở quyền nhúng riêng trên `/lead-form-wp`: xóa `X-Frame-Options` và thiết lập `Content-Security-Policy: frame-ancestors 'self' http://localhost:8080 http://127.0.0.1:8080 https://shop.tramhuongthanhhang.me` (trong khi `/web/login` giữ nguyên `X-Frame-Options: SAMEORIGIN` và `frame-ancestors 'self'`).
  - Gắn option WordPress `th_odoo_lead_form_url` = `https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult` lên cả `/lien-he/` và `/#dang-ky-tu-van`; nâng cấp `th-storefront.js` kiểm thực chặt `Origin` của `postMessage` tự co giãn chiều cao khung (`615px` trên `/lien-he/`, `410px` trên `/`) không cắt nút và không hiện thanh cuộn thừa.
- **Vế 2 — Webhook WooCommerce `Order created` → Odoo 18 CRM (`Automation Rule` `On webhook` + `Log Calls`):**
  - Sinh `TH_WEBHOOK_TOKEN` trong `.env` cục bộ (không in lộ log/code) và đồng bộ vào `ir.config_parameter` (`th_crm.woo_webhook_secret`).
  - Tạo `Automation Rule #1` (`[A4.8] Webhook Đơn hàng WooCommerce (Order created)`, Model `crm.lead`, Trigger `on_webhook`, `log_webhook_calls = True`, `Target Record: model.search([], limit=1)`, `Execute Code: model.sudo().th_process_woo_order_webhook_from_request()`).
  - Xử lý sạch gói Ping khởi tạo (`HTTP 200`), xác thực chữ ký `X-WC-Webhook-Signature` (`HMAC-SHA256`), chống trùng đơn `[WC-#<number>]`, tìm khách hàng cũ ở chế độ `READ-ONLY` (tuyệt đối không sửa `KH-001`–`KH-018`) hoặc tạo `res.partner` mới + tạo `crm.lead` (`Opportunity`) kèm mã đơn WooCommerce, danh sách SKU/số lượng, tổng tiền `COD (VND)` và nguồn `Website_WP / WooCommerce`.
  - Bổ sung `woocommerce_webhook_deliver_async -> false` trong `wp-theme/th-storefront-child/functions.php` và kích hoạt WooCommerce Webhook `#1` (`topic: order.created`, `status: active`, `failure_count: 0`) trỏ trực tiếp về `https://odoo.tramhuongthanhhang.me/web/hook/<uuid>` qua Cloudflare Tunnel.

## 2. File đã tạo / chỉnh sửa trong phiên Issue 03
- Tạo mới:
  - `addons/th_crm_social_webhook/__manifest__.py`
  - `addons/th_crm_social_webhook/__init__.py`
  - `addons/th_crm_social_webhook/models/__init__.py`
  - `addons/th_crm_social_webhook/models/crm_lead_integration.py`
  - `addons/th_crm_social_webhook/controllers/__init__.py`
  - `addons/th_crm_social_webhook/controllers/lead_form_wp.py`
  - `addons/th_crm_social_webhook/views/lead_form_wp_templates.xml`
  - `addons/th_crm_social_webhook/static/src/css/lead-form-wp.css`
  - `.scratch/wp-woo-a48/scripts/provision_issue03.py`
  - `.scratch/wp-woo-a48/scripts/verify_issue03.py`
  - `.scratch/wp-woo-a48/scripts/cleanup_demo_a48.py`
- Chỉnh sửa:
  - `.gitignore` (chặn `.scratch/backups/`, `*.dump`, `*.sql`)
  - `wp-theme/th-storefront-child/assets/js/th-storefront.js`
  - `wp-theme/th-storefront-child/assets/css/th-storefront.css`
  - `wp-theme/th-storefront-child/functions.php`
  - `.env` (cục bộ, gitignored — bổ sung `TH_WEBHOOK_TOKEN`)
  - `.scratch/handoff.md`

## 3. Kết quả kiểm chứng & Bản ghi `[DEMO-A48]` đang giữ lại theo yêu cầu
- **Kiểm chứng `verify_issue03.py`: 100% PASS** (`0` Traceback trong `odoo_crm_web`, headers Cloudflare public khớp chuẩn, baseline nguyên vẹn: `36` SKU, `18` KH `KH-001`–`KH-018`, `21` Cơ hội `[CH-001]`–`[CH-021]`, `7` `sale.order`).
- **2 bản ghi `[DEMO-A48]` đang giữ nguyên trên `crm_thanhhang` để đối chiếu và dùng tiếp cho Issue 04:**
  1. **Từ `/lead-form-wp` (`<iframe>`):**
     - `crm.lead` **`#26`**: `[DEMO-A48] Nguyễn Văn Test - Tư vấn Chuỗi hạt trầm` (`type='opportunity'`, `stage='Mới tiếp nhận'`, `team='Đội Tư Vấn Khách Lẻ & VIP'`, `source_id='Website_WP'`, `medium_id='iframe_consult'`).
     - `res.partner` **`#54`**: `[DEMO-A48] Nguyễn Văn Test` (`0919888481`, `demo.a48.lead@example.com`).
  2. **Từ WooCommerce COD Order `#38` (`SP-CH-004`, `1.150.000 ₫`, Webhook `HTTP 200 OK`, Delivery ID `12f69f6de8f714ab5c064d440b4fa369`):**
     - `crm.lead` **`#25`**: `[DEMO-A48] Đơn COD [WC-#38] - Trần Văn Đơn COD` (`type='opportunity'`, `expected_revenue=1150000.0`, `source_id='Website_WP'`, `medium_id='WooCommerce'`).
     - `res.partner` **`#53`**: `[DEMO-A48] Trần Văn Đơn COD` (`0919888482`, `demo.a48.cod@example.com`).
  3. **Odoo Webhook Logs (`ir.logging`, `path='base_automation(1)'`):**
     - Log `#1` (`INFO`): gói Ping khởi tạo (`HTTP 200`).
     - Log `#2` (`INFO`): payload đơn hàng WooCommerce `#38` (`HTTP 200`, xác thực `HMAC-SHA256` hợp lệ).
- **Script dọn sạch khi cần:** `python .scratch/wp-woo-a48/scripts/cleanup_demo_a48.py` (mặc định `--dry-run`, thêm `--confirm` để xóa riêng các bản ghi `[DEMO-A48]`).

## 4. Bước tiếp theo cho phiên kế tiếp
- Thực hiện **Issue 04** (`.scratch/wp-woo-a48/issues/04-e2e-verify-and-chapter5.md`): chụp đủ bộ ảnh minh chứng Chương 5 vào `output_baocao/screenshots/chuong5/` (che kín Webhook URL/Token bằng `Pillow`), dọn bản ghi `[DEMO-A48]` sau khi chụp xong, viết `output_baocao/scripts/ch5_wordpress.py` theo chuẩn `uit-crm-style` và xuất lại `output_baocao/Report - Nhóm 06.docx`.
