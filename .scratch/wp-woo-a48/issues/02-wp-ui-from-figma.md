# Issue 02 — Thiết kế 3 Màn hình Figma & Dựng Giao diện WordPress theo `DESIGN.md`

## 1. Mục tiêu
Sử dụng Figma MCP kết hợp bộ kỹ năng chuẩn để vẽ 3 màn hình giao diện cửa hàng **Trầm Hương Thanh Hằng** tuân thủ chặt chẽ hệ thống token trong `DESIGN.md`, sau đó chuyển hóa thiết kế thành giao diện thực tế trên WordPress/WooCommerce (3 trang chính + luồng Giỏ hàng/Thanh toán COD).

## 2. Kỹ năng & Tài liệu Bắt buộc Đọc Trước Khi Làm
- Tài liệu: `DESIGN.md`, `CONTEXT.md`.
- Kỹ năng Figma bắt buộc nạp đúng thứ tự trước khi gọi công cụ MCP:
  1. `figma-create-new-file` (trước khi tạo file Figma mới).
  2. `figma-use` (trước mọi thao tác dựng frame, biến màu, typography, auto-layout trên Figma).
  3. `figma-design-to-code` (trước khi đọc ngữ cảnh thiết kế từ Figma để chuyển sang theme/CSS WordPress).

## 3. Các Bước Thực hiện Chi tiết
1. **Thiết lập Variables & Styles trên Figma từ `DESIGN.md`:**
   - Khởi tạo bảng biến màu đúng mã Hex: Primary `#5C3A21` (hover `#482D19`), Secondary `#C59B43` (giới hạn `< 10%` diện tích), Surface `#FAF6F0`, Card `#FFFFFF`, Border `#E6DDD2`, Text `#2A1E17` / `#635147`, Error `#B3261E`, Success `#2E6B4E`.
   - Khai báo Text Styles hỗ trợ tiếng Việt với `Plus Jakarta Sans` (Heading), `Manrope` (Body/Form) và `ui-monospace` (mã SKU `SP-...`), lưới Desktop `1280px` (`12` cột) và Mobile `390px` (`4` cột).
2. **Dựng 3 Frame Màn hình Chuẩn trên Figma:**
   - **Frame 1 — `Trang chủ`:** Header 3 mục (*Trang chủ – Sản phẩm – Liên hệ*) + icon Giỏ hàng; khối Hero giới thiệu Trầm Hương Thanh Hằng (`64 Cộng Hòa, Tân Bình`); lưới 3 sản phẩm nổi bật; chân trang thông tin liên hệ gọn sạch.
   - **Frame 2 — `Sản phẩm`:** Tiêu đề danh mục kèm chú thích *Giá giả định mô phỏng phục vụ đồ án*; lưới 3 cột hiển thị đầy đủ 6 thẻ sản phẩm WooCommerce (bo góc `1rem`, badge mã `SP-...` bằng `ui-monospace`, giá `VND`, nút `"Thêm vào giỏ"` bo góc `0.5rem` màu `#5C3A21`).
   - **Frame 3 — `Liên hệ`:** Bố cục 2 cột gồm thông tin showroom `64 Cộng Hòa` bên trái (`5` cột) và khung thẻ trắng bo góc `1rem` nhúng biểu mẫu tư vấn `<iframe>` bên phải (`7` cột).
3. **Hiện thực Giao diện lên WordPress (`localhost:8080`):**
   - Áp dụng `figma-design-to-code` để cấu hình theme/template và CSS tùy chỉnh trên WordPress khớp bố cục, khoảng cách, bo góc và bảng màu của 3 Frame Figma.
   - Cấu hình thanh điều hướng chính gồm đúng 3 mục phẳng: `Trang chủ`, `Sản phẩm`, `Liên hệ` kèm nút `Giỏ hàng`.
   - Đồng bộ màu sắc và font chữ cho trang `Giỏ hàng` và `Thanh toán COD` của WooCommerce.

## 4. Tiêu chí Nghiệm thu (Acceptance Criteria)
- [ ] File Figma có đủ biến màu/chữ và 3 Frame (`Trang chủ`, `Sản phẩm`, `Liên hệ`) đúng chuẩn `DESIGN.md`, tỷ lệ màu vàng đồng `#C59B43` dưới `10%`.
- [ ] Giao diện WordPress trên trình duyệt khớp với thiết kế Figma, hiển thị tiếng Việt sắc nét với `Plus Jakarta Sans` & `Manrope`, mã `SP-...` dùng `ui-monospace`.
- [ ] Luồng từ trang `Sản phẩm` -> `Thêm vào giỏ` -> `Giỏ hàng` -> `Thanh toán COD` hiển thị đồng nhất, không vỡ bố cục ở `1280px` và `390px`.
