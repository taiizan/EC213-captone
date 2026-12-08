# Issue 02 — Thiết kế Màn hình Figma & Dựng Giao diện WordPress theo `DESIGN.md` v3.0.0

## 1. Mục tiêu
Sử dụng Figma MCP kết hợp bộ kỹ năng chuẩn để vẽ bộ màn hình **Modern Eastern Minimalism – Light Mode (`DESIGN.md` v3.0.0)** cho cửa hàng **Trầm Hương Thanh Hằng** (`Desktop 1280px` và `Mobile 390px`), sau đó chuyển hóa thành CSS/template cho WordPress/WooCommerce (`3` trang chính + luồng Giỏ hàng/Thanh toán COD).

## 2. Kỹ năng & Tài liệu Bắt buộc Đọc Trước Khi Làm
- Tài liệu: `DESIGN.md` (v3.0.0), `CONTEXT.md`.
- Kỹ năng Figma bắt buộc nạp đúng thứ tự trước khi gọi công cụ MCP:
  1. `figma-create-new-file` (nếu tạo file mới).
  2. `figma-use` (trước mọi thao tác dựng frame, biến màu, typography, auto-layout trên Figma).
  3. `figma-design-to-code` (trước khi chuyển CSS/HTML từ Figma sang WordPress).

## 3. Các Bước Thực hiện Chi tiết
1. **Thiết lập Variables & Styles trên Figma từ `DESIGN.md` v3.0.0:**
   - Khởi tạo bảng biến màu Light Mode: `bg_canvas #FAFAF7`, `surface_card #FFFFFF`, `surface_subtle #F2EDE4`, `primary #2C211D` (hover `#42322C`, chữ `#FFFFFF`), `brand_accent_crimson #8F1D18`, `accent_gold #B58B3B` (`< 5%` diện tích), `text_primary #1F1916`, `text_secondary #635750`, `control_border #8C827A`, `success #2E7D52`, `error #B42318`.
   - Khai báo Text Styles hỗ trợ tiếng Việt với `Plus Jakarta Sans` (Heading 600–700), `Manrope` (Body/UI 400–600; input `16px`) và `ui-monospace` (hiển thị trên Figma bằng `JetBrains Mono` cho mã SKU `SP-...`); lưới Desktop `1280px` (`max-width: 1200px`, `12` cột, gutter `24px`) và Mobile `390px` (`4` cột, gutter `16px`).
2. **Dựng 6 Frame Màn hình Chuẩn v3.0.0 trên Figma (Desktop `1280px` + Mobile `390px`):**
   - **Trang chủ (`01_TrangChu_1280` & `01_TrangChu_390`):** Header 1 tầng `72px` (`logo_tramhuong_thanhhang.png` `44×44px` + 4 mục + Tìm kiếm + Giỏ hàng); Hero 2 cột bo `24px`; 1 dòng chú thích giá giả định ở đầu danh mục + lưới `6` SKU nổi bật (tối đa 3 lớp thông tin); khối Về chúng tôi `2` cột + `3` điểm nhấn (không Tin tức); khối Tư vấn card `#FFFFFF` (`860px`) trong section `#F2EDE4`; Footer `3` cột `#F2EDE4`.
   - **Sản phẩm (`02_SanPham_Woo_1280` & `02_SanPham_Woo_390`):** Breadcrumb + 1 dòng chú thích giá giả định; `7` chip lọc nhóm hàng bo tròn; lưới `6` thẻ sản phẩm WooCommerce (`16px` radius, tag mã `SP-...`, giá `VND` màu `#1F1916`, nút `"Thêm vào giỏ"` `#2C211D`) + Giỏ hàng mini `COD`.
   - **Liên hệ (`03_LienHe_iFrame_1280` & `03_LienHe_iFrame_390`):** Bố cục `2` cột gồm thông tin showroom `64 Cộng Hòa` + bản đồ sáng bên trái (`5` cột) và card trắng `#FFFFFF` bo `24px` nhúng liền mạch biểu mẫu `/lead-form-wp` bên phải (`7` cột, không lồng 2 lớp viền).
3. **Hiện thực Giao diện lên WordPress (`localhost:8080`):**
   - Áp dụng bộ stylesheet `.scratch/wp-woo-a48/theme-v3/th-storefront.css` cho theme WordPress/WooCommerce.
   - Cấu hình thanh điều hướng 1 tầng gồm `4` mục: `Trang chủ`, `Sản phẩm`, `Về chúng tôi`, `Liên hệ` kèm Tìm kiếm và Giỏ hàng.
   - Đồng bộ màu sắc Light Mode và font chữ cho trang `Giỏ hàng` và `Thanh toán COD` của WooCommerce.

## 4. Tiêu chí Nghiệm thu (Acceptance Criteria)
- [ ] Page v3.0 trên Figma có đủ biến màu/chữ Light Mode và `6` Frame (`1280px` & `390px`) đúng `DESIGN.md` v3.0.0, tỷ lệ `#B58B3B` dưới `5%`, không có chi tiết trang trí hoa văn thừa.
- [ ] Giao diện WordPress trên trình duyệt khớp thiết kế Figma, hiển thị tiếng Việt sắc nét với `Plus Jakarta Sans` & `Manrope`, mã `SP-...` dùng `ui-monospace`, đạt tương phản WCAG AA (`>= 4.5:1` chữ, `>= 3:1` control border).
- [ ] Luồng từ trang `Sản phẩm` -> `Thêm vào giỏ` -> `Giỏ hàng` -> `Thanh toán COD` và nhúng `<iframe>` `/lead-form-wp` hiển thị liền mạch, không vỡ bố cục ở `1280px` và `390px`.
