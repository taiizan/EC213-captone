# Handoff — Trạng thái Dự án Nhóm 06 (Trầm Hương Thanh Hằng)

**Cập nhật:** 2026-12-08
**Phạm vi phiên vừa rồi:** Hoàn tất **Issue 01** (`01-wp-woo-docker-setup.md`) và **Issue 02** (`02-wp-ui-from-figma.md`) — dựng hạ tầng Docker `WordPress + WooCommerce + MariaDB` độc lập tại `http://localhost:8080`, nạp 7 danh mục & 6 SKU kèm ảnh thật, và đóng gói **WordPress Child Theme (`th-storefront-child`)** chuẩn **`DESIGN.md` v3.0.0 (Modern Eastern Minimalism – Light Mode)** khớp 6 Frame Figma v3.0 (`1280px` & `390px`). Không đụng `docker-compose.yml` của Odoo, database `crm_thanhhang`, `addons/` hay `output_baocao/`.

## 1. Các việc đã hoàn tất
- **Hạ tầng Docker độc lập (`docker-compose.wp.yml`):**
  - Container `th_wp_db` (`mariadb:10.11`, `Healthy`) và `th_wp_app` (`wordpress:latest`, cổng `8080:80`) trên mạng riêng `th_wp_net` & volume riêng `th_wp_data`, `th_wp_db_data`.
  - Mount trực tiếp mã nguồn Child Theme `./wp-theme/th-storefront-child:/var/www/html/wp-content/themes/th-storefront-child` để lưu trữ trong Git.
- **WordPress Child Theme (`wp-theme/th-storefront-child/`):**
  - Kế thừa `Template: storefront`, nạp `Plus Jakarta Sans` (600–700) & `Manrope` (400–700) hỗ trợ đầy đủ dấu tiếng Việt, `ui-monospace` cho mã `SP-...`.
  - Áp dụng HTML ngữ nghĩa & CSS hiện đại: `<header>` 1 tầng sticky glassmorphic (`72px` Desktop / `64px` Mobile), `<nav>`, `<search>`, HTML Popover API (`popover="auto"`) cho menu/tìm kiếm di động, `<nav aria-label="Breadcrumbs"><ol>`, `<article class="th-card">`, `fetchpriority="high"` cho ảnh Hero LCP, `loading="lazy"` cho ảnh bên dưới, logo tròn sắc nét `logo-thanh-hang.png` (`312×310`).
  - Bảo toàn 100% cơ chế Giỏ hàng AJAX (`wc-add-to-cart`, `woocommerce_add_to_cart_fragments` cập nhật trực tiếp badge Header và thẻ `Giỏ hàng tạm tính` trên `/san-pham/`), trang `/gio-hang/` và trang `/thanh-toan/` (`woocommerce-checkout`, phương thức `COD` `VND`, nút `#place_order`).
  - Dựng sẵn khung chờ `<iframe class="th-lead-iframe">` tại đúng vị trí thiết kế Figma v3.0 trên cả `Trang chủ` (`#dang-ky-tu-van`, card `860px`) và trang `Liên hệ` (`/lien-he/`, cột phải `7` cột). Khi Issue 03 cập nhật option `th_odoo_lead_form_url`, `<iframe>` sẽ tự động chuyển từ route preview nội bộ `/?th_lead_form_preview=1` sang URL thật `https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult`.

## 2. File đã tạo / chỉnh sửa trên workspace
- Tạo mới:
  - `docker-compose.wp.yml`
  - `wp-theme/th-storefront-child/style.css`
  - `wp-theme/th-storefront-child/functions.php`
  - `wp-theme/th-storefront-child/header.php`
  - `wp-theme/th-storefront-child/footer.php`
  - `wp-theme/th-storefront-child/front-page.php`
  - `wp-theme/th-storefront-child/page-lien-he.php`
  - `wp-theme/th-storefront-child/page.php`
  - `wp-theme/th-storefront-child/template-parts/consult-card.php`
  - `wp-theme/th-storefront-child/woocommerce/archive-product.php`
  - `wp-theme/th-storefront-child/assets/css/th-storefront.css`
  - `wp-theme/th-storefront-child/assets/js/th-storefront.js`
  - `wp-theme/th-storefront-child/assets/images/` (`logo-thanh-hang.png`, `logo_tramhuong_thanhhang.png`, `hero-showroom.jpg`, `about-showroom.jpg`)
  - `wp-theme/th-storefront-child/assets/icons/` (`13` file SVG tải từ Figma v3.0, không còn URL tạm)
  - `.scratch/wp-woo-a48/scripts/` (`setup_wp_woo.php`, `provision_issue01.py`, `verify_issue01.py`, `verify_issue02.py`)
- Chỉnh sửa:
  - `.env.example`, `.env` (cục bộ, gitignored), `.scratch/handoff.md`

## 3. Kết quả kiểm chứng gần nhất
- `python .scratch/wp-woo-a48/scripts/verify_issue01.py` & `verify_issue02.py`: **100% PASS** (`40` tài nguyên tĩnh HTTP 200, `0` lỗi PHP, `0` URL tạm Figma, `0` từ cấm Zero-Leak, `0` thay đổi trên `docker-compose.yml` / `addons/` / `output_baocao/`).
- Kiểm chứng Browser Agent thực tế trên `http://localhost:8080` ở cả **Desktop (`1280×900`)** và **Mobile (`390×844`)**: `0px` tràn ngang trên cả 5 route (`/`, `/san-pham/`, `/lien-he/`, `/gio-hang/`, `/thanh-toan/`), menu Popover di động đóng/mở chuẩn, khung `<iframe>` hiển thị liền mạch trên nền `#FFFFFF`, bấm `Thêm vào giỏ` cập nhật tức thời giỏ hàng AJAX và Checkout `COD` hoạt động nguyên vẹn.

## 4. Bước tiếp theo cho phiên kế tiếp
1. Xác nhận đã lưu bản sao lưu `.zip` của cơ sở dữ liệu `crm_thanhhang` trước khi sửa `addons/`.
2. Thực hiện **Issue 03** (`.scratch/wp-woo-a48/issues/03-odoo-leadform-iframe-and-woo-webhook.md`):
   - Mở route công khai `/lead-form-wp` trên module `addons/th_crm_social_webhook/` của Odoo 18 (dùng sẵn `.scratch/wp-woo-a48/theme-v3/lead-form-wp.css` & `lead-form-wp-template.xml`, cho phép nhúng `<iframe>`), sau đó chạy `wp option update th_odoo_lead_form_url "https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult"` trên `th_wp_app`.
   - Thiết lập Webhook `Order created` từ WooCommerce bắn đơn `COD` sang endpoint Odoo 18.
3. Thực hiện **Issue 04** (`04-e2e-verify-and-chapter5.md`): kiểm thử E2E `[DEMO-A48]`, chụp bộ ảnh minh chứng và nối Chương 5 vào báo cáo.
