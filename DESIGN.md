---
system: Tram Huong Thanh Hang Web & Figma Design System
version: 1.0.0
scope: WordPress + WooCommerce Storefront (A4.8) & Embedded Odoo 18 Lead Form
tokens:
  colors:
    primary: "#5C3A21"
    primary_hover: "#482D19"
    secondary: "#C59B43"
    secondary_max_area_ratio: "10%"
    surface: "#FAF6F0"
    card: "#FFFFFF"
    border: "#E6DDD2"
    text_primary: "#2A1E17"
    text_secondary: "#635147"
    error: "#B3261E"
    success: "#2E6B4E"
  typography:
    heading_font: "Plus Jakarta Sans"
    body_font: "Manrope"
    mono_font: "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    vietnamese_subset: true
    scale:
      h1: { size: "2.25rem", line_height: "2.75rem", weight: 700 }
      h2: { size: "1.75rem", line_height: "2.25rem", weight: 700 }
      h3: { size: "1.25rem", line_height: "1.75rem", weight: 600 }
      body: { size: "1rem", line_height: "1.6rem", weight: 400 }
      caption: { size: "0.875rem", line_height: "1.25rem", weight: 500 }
      mono_code: { size: "0.8125rem", line_height: "1.25rem", weight: 500 }
  grid:
    desktop:
      viewport_width: "1280px"
      columns: 12
      gutter: "24px"
      margin: "64px"
    mobile:
      viewport_width: "390px"
      columns: 4
      gutter: "16px"
      margin: "16px"
  radius:
    control: "0.5rem"
    card: "1rem"
  elevation:
    card_rest: "0 2px 10px rgba(42, 30, 23, 0.05)"
    card_hover: "0 8px 24px rgba(42, 30, 23, 0.09)"
---

# DESIGN.md — Hệ thống Thiết kế Giao diện Trầm Hương Thanh Hằng (A4.8)

> **Phạm vi áp dụng:** Chỉ dùng cho thiết kế Frame Figma và giao diện Web `WordPress + WooCommerce` cùng trang nhúng `/lead-form-wp` của hạng mục `A4.8`. Tài liệu báo cáo học thuật `.docx` của UIT giữ nguyên nền trắng, chữ đen, font `Times New Roman` theo `.agent/skills/uit-crm-style/SKILL.md`.

## 1. Triết lý Thị giác & Bảng màu (Color Palette)
Phong cách **Ấm mộc – Tĩnh tại – Thủ công truyền thống Việt Nam**, đặt sản phẩm gỗ trầm tự nhiên làm trung tâm trên nền kem sáng thoáng đãng:

| Vai trò | Token | Mã Hex | Quy tắc sử dụng |
| :--- | :--- | :--- | :--- |
| **Primary** | `colors.primary` | `#5C3A21` | Nâu gỗ trầm chủ đạo: nút hành động chính (CTA), tiêu đề thương hiệu, trạng thái active. |
| **Primary Hover** | `colors.primary_hover` | `#482D19` | Trạng thái hover/focus của nút CTA chính và liên kết quan trọng. |
| **Secondary** | `colors.secondary` | `#C59B43` | Vàng đồng điểm nhấn (**chiếm `< 10%` diện tích màn hình**): chỉ dùng cho huy hiệu số lượng giỏ hàng, viền mảnh phân cách, nhãn danh mục nổi bật. |
| **Surface** | `colors.surface` | `#FAF6F0` | Nền tổng thể của các trang WordPress và nền trang nhúng Lead Form để tạo cảm giác liền mạch. |
| **Card** | `colors.card` | `#FFFFFF` | Nền thẻ sản phẩm WooCommerce, khung giỏ hàng và khung chứa biểu mẫu liên hệ. |
| **Text Primary** | `colors.text_primary` | `#2A1E17` | Nâu đen trầm cho tiêu đề, tên sản phẩm, giá bán (độ tương phản WCAG AA trên nền `#FAF6F0` & `#FFFFFF`). |
| **Text Secondary** | `colors.text_secondary` | `#635147` | Mô tả ngắn, nhãn phụ, chú thích *"Giá giả định mô phỏng phục vụ đồ án"*. |
| **Semantic** | `error` / `success` | `#B3261E` / `#2E6B4E` | Thông báo lỗi kiểm tra trường nhập liệu (`#B3261E`) và trạng thái gửi Lead / đặt đơn COD thành công (`#2E6B4E`). |

## 2. Hệ thống Chữ viết Tiếng Việt (Typography)
- **Tiêu đề (`Plus Jakarta Sans`, subset `vietnamese`):** Nét chữ hiện đại, rõ dấu thanh tiếng Việt (`ấ, ầ, ẩ, ẫ, ậ, ư, ơ`), dùng cho thương hiệu, Heading `H1 -> H3` và tên sản phẩm.
- **Nội dung & Biểu mẫu (`Manrope`, subset `vietnamese`):** Dễ đọc ở kích thước `14px–16px`, dùng cho đoạn mô tả, nhãn ô nhập liệu (`Label`), nút bấm và bảng giỏ hàng.
- **Mã định danh (`ui-monospace`):** **Chỉ dùng riêng** cho mã SKU sản phẩm (`SP-...`) và mã đơn hàng WooCommerce/Odoo để phân biệt rõ dữ liệu nghiệp vụ với văn bản thường.

## 3. Lưới Bố cục & Bo góc (Layout Grid & Geometry)
- **Desktop (`1280px`):** Lưới `12` cột, khoảng cách cột (`gutter`) `24px`, lề hai bên (`margin`) `64px` (vùng nội dung tối đa `1152px`). Lưới danh sách sản phẩm hiển thị `3` thẻ/hàng (mỗi thẻ chiếm `4` cột).
- **Mobile (`390px`):** Lưới `4` cột, `gutter` `16px`, `margin` `16px`. Lưới sản phẩm xếp `1` thẻ/hàng (chiếm trọn `4` cột) hoặc `2` cột thu gọn.
- **Bo góc chuẩn:**
  - `0.5rem` (`8px`): Toàn bộ nút bấm (`Button`), ô nhập liệu (`Input`, `Select`, `Textarea`) và huy hiệu nhỏ (`Badge`).
  - `1rem` (`16px`): Thẻ sản phẩm (`Product Card`), khối tóm tắt giỏ hàng và khung thẻ chứa `<iframe>` Lead Form.

## 4. Đặc tả Component Cốt lõi

### 4.1. Header Điều hướng 3 Mục (*Trang chủ – Sản phẩm – Liên hệ*)
- Chiều cao `72px` (Desktop) / `60px` (Mobile), nền `#FFFFFF` hoặc `#FAF6F0` cố định phía trên kèm đường viền dưới `1px solid #E6DDD2`.
- **Cột trái:** Cụm tên thương hiệu **Trầm Hương Thanh Hằng** (`Plus Jakarta Sans` Bold `20px`, màu `#5C3A21`) kèm dòng phụ nhỏ `64 Cộng Hòa, Tân Bình`.
- **Cụm điều hướng trung tâm:** Đúng **3 mục phẳng** không menu đa cấp: `Trang chủ`, `Sản phẩm`, `Liên hệ` (`Manrope` Medium `16px`, màu `#2A1E17`; mục đang chọn gạch chân `2px` màu `#C59B43` và đổi chữ sang `#5C3A21`).
- **Cột phải:** Nút `Giỏ hàng` hiển thị icon túi hàng kèm vòng tròn đếm số lượng nền vàng đồng `#C59B43` (chữ `#2A1E17` đậm).

### 4.2. Thẻ Sản phẩm WooCommerce (Product Card)
- Khung thẻ nền `#FFFFFF`, viền `1px solid #E6DDD2`, bo góc `1rem`, padding nội dung `16px`, đổ bóng nhẹ `card_rest` (nâng lên `card_hover` khi di chuột).
- **Khung ảnh:** Tỷ lệ vuông `1:1`, bo góc trên `1rem`, nền chờ `#FAF6F0`, hiển thị ảnh thật của SKU trích xuất từ hệ thống.
- **Thông tin định danh:** Dòng trên cùng gồm nhãn nhóm hàng màu `#635147` bên trái và mã SKU `SP-...` in bằng `ui-monospace` (`13px`, nền `#FAF6F0`, bo góc `0.5rem`, padding `2px 8px`) bên phải.
- **Tên & Giá bán:** Tên sản phẩm giới hạn tối đa 2 dòng (`Plus Jakarta Sans` SemiBold `18px`, `#2A1E17`); giá bán định dạng `1.250.000 ₫` (`Manrope` Bold `18px`, `#5C3A21`) kèm dòng chú thích nhỏ `12px` màu `#635147` (*"Giá mô phỏng đồ án"*).
- **Hành động:** Nút full-width `"Thêm vào giỏ"` cao `42px`, nền `#5C3A21` (hover `#482D19`), chữ trắng `#FFFFFF`, bo góc `0.5rem`.

### 4.3. Khung Nhúng Lead Form `<iframe>` trên Trang Liên hệ
- Bố cục trang *Liên hệ* chia `12` cột trên Desktop:
  - **Khối trái (`5` cột):** Thông tin cửa hàng `64 Cộng Hòa, Phường 4, Quận Tân Bình, TP.HCM`, Hotline `0824.656.747`, giờ mở cửa và cam kết tư vấn trầm hương tự nhiên.
  - **Khối phải (`7` cột):** Thẻ chứa biểu mẫu nền `#FFFFFF`, viền `1px solid #E6DDD2`, bo góc `1rem`, padding `24px`.
- **Cấu hình thẻ `<iframe>` nhúng trang Odoo `/lead-form-wp`:**
  - Thuộc tính: `width="100%"`, `min-height: 560px`, `border: 0`, `loading="lazy"`, `title="Biểu mẫu đăng ký tư vấn Trầm Hương Thanh Hằng"`.
  - Trang đích `/lead-form-wp` bên phía Odoo 18 ẩn toàn bộ Header/Footer mặc định của Odoo Website, dùng chung nền `#FFFFFF` / `#FAF6F0`, ô input viền `#E6DDD2` bo góc `0.5rem` và nút gửi `"Gửi yêu cầu tư vấn"` màu `#5C3A21` để người dùng cảm nhận như một biểu mẫu bản địa ngay trên WordPress.
