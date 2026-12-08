# PRD — Tích hợp Website WordPress / WooCommerce với Odoo 18 CRM (Tiêu chí A4.8)

## 1. Bối cảnh & Mục tiêu
Website chính thức hiện tại của **Cơ sở kinh doanh Trầm Hương Thanh Hằng** (`https://tramhuongthanhhang.com/`, bộ ảnh khảo sát lưu tại `.scratch/wp-woo-a48/reference/`) mới dừng ở dạng catalog trưng bày tĩnh: toàn bộ sản phẩm hiển thị nhãn `"Liên hệ"`, chưa có giỏ hàng đặt mua trực tuyến, và biểu mẫu *"Đăng Ký Tư Vấn Theo Yêu Cầu"* ở cuối trang chưa nối tự động vào hệ thống CRM.

Hạng mục `A4.8` thiết kế và xây dựng phiên bản Storefront `WordPress + WooCommerce` theo hệ thống thiết kế **`DESIGN.md` v3.0.0 (Modern Eastern Minimalism – Light Mode)**: nền trắng ngà `#FAFAF7`, thẻ `#FFFFFF` viền hairline, màu chính nâu gỗ trầm `#2C211D`, điểm nhấn di sản đỏ son mài `#8F1D18` và vàng đồng nhám `#B58B3B` (`< 5%` diện tích), giữ nguyên logo tròn `logo_tramhuong_thanhhang.png` cùng ảnh showroom thực tế, đồng thời hoàn thiện **2 luồng tích hợp thời gian thực về Odoo 18 Community (`crm_thanhhang`)**:
1. **Luồng thu thập đầu mối tư vấn (`Lead Form <iframe>`):** Khối **"Đăng Ký Tư Vấn Theo Yêu Cầu"** nhúng trực tiếp biểu mẫu `/lead-form-wp` từ Odoo 18 (ẩn Header/Footer, style nền `#FFFFFF` hòa nhập liền mạch với card trắng trên WordPress), tự động tạo bản ghi `crm.lead` kèm tham số nguồn `UTM` ngay khi khách bấm đăng ký.
2. **Luồng thương mại điện tử (`WooCommerce COD -> Odoo Webhook`):** Hiển thị `6` mã SKU tiêu biểu trích xuất `READ-ONLY` từ `36` SKU trên `crm_thanhhang` kèm **giá giả định mô phỏng** và nút **Thêm vào giỏ**; khi khách đặt đơn `COD` (`VND`), WooCommerce tự động bắn Webhook `Order created` về Odoo 18 để tạo/cập nhật `res.partner` và sinh cơ hội / đơn hàng tương ứng.

## 2. Cấu trúc Trang & Bố cục Chuẩn `DESIGN.md` v3.0.0

### 2.1. Sơ đồ Khối Storefront (Desktop `1280px` & Mobile `390px`)
1. **Header 1 tầng duy nhất (`72px` Desktop / `64px` Mobile, Sticky Glassmorphic):**
   - Nền `rgba(250, 250, 247, 0.92)` có `backdrop-filter: blur(12px)`, viền đáy hairline.
   - Trái: Logo tròn nguyên bản `logo_tramhuong_thanhhang.png` (`44×44px`) đặt trực tiếp trên nền sáng + tên `Trầm Hương Thanh Hằng`.
   - Giữa: `4` mục điều hướng gọn (`Trang chủ` – `Sản phẩm` – `Về chúng tôi` – `Liên hệ`), trạng thái active dùng chữ đậm `#1F1916` + gạch chân mảnh `2px`.
   - Phải: Tìm kiếm tối giản + nút **Giỏ hàng WooCommerce** có badge số lượng nền `#2C211D` chữ trắng.
2. **Hero Section (Bo góc `24px`, `max-width: 1200px`):**
   - Trái (`5` cột, nền cát kem `#F2EDE4`): nhãn phụ `Showroom 64 Cộng Hòa · TP.HCM`, tiêu đề `H1` (*"Tinh hoa trầm Việt – Giá trị vượt thời gian"*), mô tả tối đa `2` dòng, `2` nút hành động (`Khám phá sản phẩm` `#2C211D` & `Đăng ký tư vấn` viền `#8C827A`).
   - Phải (`7` cột): ảnh không gian tủ gỗ trưng bày showroom thật tại `64 Cộng Hòa`, không chèn chữ đè lên ảnh.
3. **Danh mục & Lưới Sản phẩm WooCommerce (`6` SKU tiêu biểu):**
   - Thanh lọc nhanh `7` nhóm sản phẩm trầm hương & gỗ quý dạng chip bo tròn (`Nhang trầm`, `Chuỗi hạt trầm`, `Cây cảnh trầm`, `Lư xông trầm`, `Trầm hút thuốc`, `Tượng Phật trầm`, `Tử đàn & Gỗ sưa`) + chip `Tất cả`.
   - Đặt **1 dòng thông báo nhỏ ngay đầu danh mục**: *"Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án."* (không lặp lại trên từng thẻ sản phẩm).
   - Mỗi thẻ sản phẩm nền `#FFFFFF` bo `16px`, ảnh vuông `1:1` gắn tag nhỏ mã `SP-...` (`ui-monospace`), dưới ảnh chỉ có tối đa `3` lớp (**Nhóm hàng** → **Tên sản phẩm** tối đa `2` dòng → **Giá bán** `#1F1916` + nút `Thêm vào giỏ` `#2C211D`).
4. **Khối "Về chúng tôi":**
   - Bố cục `2` cột cân xứng trên `#FAFAF7` (ảnh showroom bo góc `16px` + nội dung súc tích về `7` nhóm sản phẩm kèm `3` điểm nhấn ngắn gọn; **loại bỏ hoàn toàn mục "Tin tức nổi bật"**).
5. **Khối "Đăng Ký Tư Vấn Theo Yêu Cầu" (Nhúng `<iframe>` Lead Form Odoo 18):**
   - Đặt trên trang chủ và trang *Liên hệ*: card trắng `#FFFFFF` (`max-width: 860px`, bo góc `24px`) nằm trong section nền `#F2EDE4` (hoặc cột phải `7` cột tại trang *Liên hệ*), bỏ hoàn toàn nền tối và viền đỏ hoa văn.
   - Nhúng `<iframe src="https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult">` đồng bộ nền `#FFFFFF`, chữ `#1F1916`, input nền `#FAFAF7` viền `#8C827A` (cao `48px`, `16px`), nút `#2C211D` gửi thẳng dữ liệu vào `crm.lead` trên Odoo 18.
6. **Footer 3 Cột Tinh gọn (`#F2EDE4`):**
   - Cột trái: `64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh`, Hotline `0824.656.747`, Website `tramhuongthanhhang.com`, giờ mở cửa thực tế (`Thứ 2 - Thứ 6: 9h - 18h | Thứ 7 - Chủ nhật: 9h - 17h`).
   - Cột giữa: Logo tròn `logo_tramhuong_thanhhang.png` + `Trầm Hương Thanh Hằng` + bản quyền đồ án Nhóm 06 (`EC213.R12`).
   - Cột phải: Lối tắt `7` nhóm hàng trầm hương & kết nối Fanpage Facebook chính thức.

## 3. Kiến trúc Kết nối Kỹ thuật & Ràng buộc (Guardrails)
- **Hạ tầng tách biệt (`docker-compose.wp.yml`):** `WordPress` + `WooCommerce` + `MariaDB` chạy ở cổng `8080`, độc lập hoàn toàn với `docker-compose.yml` của Odoo 18 (`https://odoo.tramhuongthanhhang.me`).
- **Bảo toàn dữ liệu gốc (`crm_thanhhang`):** Chỉ truy vấn `READ-ONLY` khi đồng bộ `6` SKU mẫu sang WooCommerce; giữ nguyên vẹn `36` SKU, `18` khách hàng, `21` cơ hội và `7` báo giá gốc.
- **Phạm vi thương mại & thanh toán:** Thương mại thuần túy, đơn giá giả định mô phỏng bằng đồng `VND`, thanh toán duy nhất bằng `COD` (không dùng cổng thanh toán tự động hay API hãng giao vận bên thứ ba, không đặt cọc/tạm ứng).
- **Định danh kiểm thử:** Mọi bản ghi kiểm thử E2E mang tiền tố `[DEMO-A48]` và được xử lý sạch sẽ theo quy chuẩn trước khi chốt báo cáo.

## 4. Danh sách 4 Issues Thực thi Tuần tự
| Thứ tự | File Issue | Mục tiêu bàn giao chính |
| :---: | :--- | :--- |
| `01` | `issues/01-wp-woo-docker-setup.md` | Dựng `docker-compose.wp.yml` (WP + MariaDB cổng `8080`), cấu hình WooCommerce `VND` + `COD`, nạp `6` SKU tiêu biểu (kèm ảnh & danh mục từ `7` nhóm hàng) đọc `READ-ONLY` từ `crm_thanhhang`. |
| `02` | `issues/02-wp-ui-from-figma.md` | Thiết kế Figma v3.0.0 Light Mode (`1280px` & `390px`) theo `DESIGN.md` v3.0.0 và dựng giao diện WordPress/WooCommerce từ bộ `theme-v3/`. |
| `03` | `issues/03-odoo-leadform-iframe-and-woo-webhook.md` | Tạo trang `/lead-form-wp` trên Odoo 18 ẩn Header/Footer (style nền `#FFFFFF` liền mạch card tư vấn WordPress), gỡ `X-Frame-Options` để nhúng `<iframe>`; cấu hình Webhook Odoo 18 hứng đơn `Order created` từ WooCommerce. |
| `04` | `issues/04-e2e-verify-and-chapter5.md` | Kiểm thử E2E 1 Lead qua `<iframe>` + 1 đơn `COD` WooCommerce (`[DEMO-A48]`), chụp minh chứng vào `output_baocao/screenshots/chuong5/`, viết Chương 5 theo `uit-crm-style` và xuất lại `output_baocao/Report - Nhóm 06.docx`. |
