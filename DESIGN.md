---
system: Tram Huong Thanh Hang Web & Figma Design System
version: 3.0.0
aesthetic: "Modern Eastern Minimalism – Light Mode"
source_reference: "https://tramhuongthanhhang.com/ (.scratch/wp-woo-a48/reference/)"
scope: WordPress + WooCommerce Storefront (A4.8) & Embedded Odoo 18 Lead Form (/lead-form-wp)
brand_assets:
  logo_local: ".scratch/wp-woo-a48/reference/logo_tramhuong_thanhhang.png"
  logo_dimensions: "312x310"
  logo_rule: "Giữ nguyên bản huy hiệu tròn đỏ son viền vàng kim, hoa sen vàng phía trên; đặt trực tiếp trên nền sáng #FAFAF7 hoặc #F2EDE4 như dấu triện thương hiệu"
tokens:
  colors:
    bg_canvas: "#FAFAF7"
    surface_card: "#FFFFFF"
    surface_subtle: "#F2EDE4"
    surface_subtle_hover: "#EAE3D7"
    primary: "#2C211D"
    primary_hover: "#42322C"
    on_primary: "#FFFFFF"
    brand_accent_crimson: "#8F1D18"
    accent_gold: "#B58B3B"
    accent_gold_max_area_ratio: "5%"
    text_primary: "#1F1916"
    text_secondary: "#635750"
    hairline_border: "rgba(44, 33, 29, 0.08)"
    control_border: "#8C827A"
    focus_border: "#2C211D"
    focus_halo: "0 0 0 3px rgba(44, 33, 29, 0.12)"
    header_glass_bg: "rgba(250, 250, 247, 0.92)"
    sku_badge_bg: "rgba(250, 250, 247, 0.92)"
    success: "#2E7D52"
    error: "#B42318"
  typography:
    heading_font: "Plus Jakarta Sans"
    body_font: "Manrope"
    mono_font: "ui-monospace, SFMono-Regular, Menlo, monospace"
    vietnamese_subset: true
    input_min_font_size: "16px"
    scale:
      display_hero: { size: "2.375rem", line_height: "1.18", weight: 700, letter_spacing: "-0.02em" }
      h1_section: { size: "1.875rem", line_height: "1.25", weight: 700, letter_spacing: "-0.015em" }
      h2_block: { size: "1.375rem", line_height: "1.3", weight: 600, letter_spacing: "-0.015em" }
      h3_card: { size: "1rem", line_height: "1.45", weight: 600 }
      price: { size: "1.0625rem", line_height: "1.35", weight: 700 }
      body: { size: "1rem", line_height: "1.65", weight: 400 }
      nav_item: { size: "0.9375rem", line_height: "1.3", weight: 500 }
      control_input: { size: "1rem", line_height: "1.5", weight: 400 }
      caption: { size: "0.8125rem", line_height: "1.4", weight: 500 }
      category_label: { size: "0.75rem", line_height: "1.35", weight: 500 }
      mono_code: { size: "0.75rem", line_height: "1.35", weight: 500 }
  grid:
    desktop:
      viewport_width: "1280px"
      max_container: "1200px"
      columns: 12
      gutter: "24px"
      margin: "40px"
    mobile:
      viewport_width: "390px"
      columns: 4
      gutter: "16px"
      margin: "16px"
  spacing:
    section_py_desktop: "72px"
    section_py_mobile: "48px"
    card_padding: "16px"
    header_height_desktop: "72px"
    header_height_mobile: "64px"
    control_height: "48px"
  radius:
    control: "8px"
    card: "16px"
    hero_or_form: "24px"
    pill: "9999px"
  elevation:
    card_rest: "0 4px 20px -2px rgba(44, 33, 29, 0.05)"
    card_hover: "0 12px 32px -4px rgba(44, 33, 29, 0.10)"
  motion:
    transition_card: "transform 220ms cubic-bezier(0.22, 1, 0.36, 1), box-shadow 220ms ease"
    card_hover_translate_y: "-2px"
    reduced_motion: "@media (prefers-reduced-motion: reduce)"
---

# DESIGN.md — Hệ thống Thiết kế Trầm Hương Thanh Hằng (v3.0.0 — Modern Eastern Minimalism Light Mode)

> **Phạm vi áp dụng:** Chỉ dùng cho bộ Frame Figma `TramHuongThanhHang - A4.8 Redesign`, giao diện `WordPress + WooCommerce` (`A4.8`) và trang nhúng Odoo 18 `/lead-form-wp`. Tài liệu báo cáo học thuật `.docx` của UIT giữ nguyên khổ A4, nền trắng, chữ đen, font `Times New Roman` theo `.agent/skills/uit-crm-style/SKILL.md`.

## 1. Triết lý Thẩm mỹ & Sự Chuyển dịch từ v2.0 sang v3.0

Phiên bản `v3.0.0` thiết kế lại storefront theo hướng **Modern Eastern Minimalism – Light Mode**: giữ nguyên bản sắc di sản của **Trầm Hương Thanh Hằng** qua dấu triện logo tròn truyền thống (`logo_tramhuong_thanhhang.png`), ảnh showroom thật tại `64 Cộng Hòa` và sắc đỏ son mài / vàng đồng trầm lắng, nhưng thay thế hoàn toàn nền tối xám than (`#242220`/`#1B1918`), đỏ rực (`#CE160E`) và các đường vân mây / hoa văn góc cũ bằng kỷ luật không gian sáng, tương phản chữ cao và chi tiết tối giản:

- **Nền sáng giấy mỹ thuật (`#FAFAF7`) & Thẻ trắng (`#FFFFFF`):** Tôn sắc nâu trầm tự nhiên của chuỗi hạt, nhang trầm, lư gốm và tượng gỗ mà không gây nặng mắt.
- **Lược bỏ hoàn toàn chi tiết trang trí thừa:** Bỏ đường kẻ vân mây hai bên tiêu đề, bỏ khung viền đỏ hoa văn góc ở khối tư vấn, bỏ bóng đen đậm. Nhịp điệu trang đến từ khoảng thở dọc (`72px` trên Desktop, `48px` trên Mobile), viền hairline `rgba(44, 33, 29, 0.08)` và tỷ lệ lưới `1200px`.
- **Tiết chế sắc vàng & đỏ di sản:** Sắc vàng đồng nhám `#B58B3B` khóa chặt **`< 5%` diện tích** (chỉ dùng cho huy hiệu chất lượng hoặc nhãn nhỏ; không tô vàng toàn bộ giá bán). Đỏ son mài trầm `#8F1D18` chỉ dùng cho điểm nhấn nhỏ hoặc hover phụ, không tô tràn mảng lớn.

## 2. Bảng Màu Chuẩn hóa Light Mode (WCAG AA / AAA)

| Vai trò | Token | Giá trị | Tương phản & Quy tắc sử dụng |
| :--- | :--- | :--- | :--- |
| **Page Canvas** | `colors.bg_canvas` | `#FAFAF7` | Trắng ngà giấy mỹ thuật ấm làm nền chính toàn trang. |
| **Card / Panel** | `colors.surface_card` | `#FFFFFF` | Nền thẻ sản phẩm, giỏ hàng mini và card form tư vấn; đi kèm viền hairline `1px solid rgba(44, 33, 29, 0.08)` và bóng `0 4px 20px -2px rgba(44, 33, 29, 0.05)`. |
| **Subtle Surface** | `colors.surface_subtle` | `#F2EDE4` | Cát kem nhạt dùng cho vế chữ Hero, chip lọc chưa chọn, dải nền section Tư vấn và Footer (`#EAE3D7` khi hover). |
| **Primary Wood** | `colors.primary` | `#2C211D` | Nâu gỗ trầm đậm cho nút CTA chính (`Khám phá sản phẩm`, `Thêm vào giỏ`, `Đăng ký tư vấn`), chip đang chọn và badge giỏ hàng; chữ luôn là `#FFFFFF` (`15.2:1` AAA). Hover `#42322C`. |
| **Heritage Crimson** | `colors.brand_accent_crimson` | `#8F1D18` | Đỏ son mài trầm lấy từ dấu triện logo: chỉ dùng cho điểm nhấn nhỏ (nhãn overline, link phụ/hover) — không dùng cho viền khung dày hay mảng lớn (`7.9:1` AAA trên `#FAFAF7`). |
| **Muted Gold** | `colors.accent_gold` | `#B58B3B` | Vàng đồng nhám (`< 5%` diện tích): chỉ dùng cho badge chất lượng hoặc biểu tượng nhỏ. |
| **Text Primary** | `colors.text_primary` | `#1F1916` | Tiêu đề, tên sản phẩm, giá bán, văn bản nhập liệu (`16.8:1` AAA trên `#FAFAF7`). |
| **Text Secondary** | `colors.text_secondary` | `#635750` | Mô tả phụ, nhãn nhóm hàng, breadcrumb, giờ mở cửa (`6.8:1` AA+ trên `#FAFAF7` và `#FFFFFF`). |
| **Control Border** | `colors.control_border` | `#8C827A` | Viền tĩnh cho `<input>`, `<select>`, `<textarea>` (`3.6:1` đạt WCAG 1.4.11 `>= 3:1`). Focus chuyển `1.5px solid #2C211D` + halo `0 0 0 3px rgba(44, 33, 29, 0.12)`. |
| **Semantic Status** | `success` / `error` | `#2E7D52` / `#B42318` | Thông báo gửi form / đặt đơn COD thành công và báo lỗi validation trên nền sáng (`>= 5:1`). |

## 3. Hệ thống Chữ viết Tiếng Việt & Lưới Bố cục

- **Heading (`Plus Jakarta Sans` 600–700, tracking `-0.015em` đến `-0.02em`):** Hiển thị dấu tiếng Việt sắc gọn, hiện đại cho Hero, tiêu đề section và tên sản phẩm.
- **Body & UI Controls (`Manrope` 400–600):** Dùng cho thanh điều hướng, mô tả thương hiệu, giỏ hàng và toàn bộ form. Mọi `<input>`, `<select>`, `<textarea>` bắt buộc đặt **`font-size: 16px` (`1rem`)** và chiều cao tối thiểu `48px` để tránh iOS Safari tự động phóng to khi chạm.
- **Business Code (`ui-monospace, SFMono-Regular, Menlo, monospace`):** Chỉ dùng cho mã SKU (`SP-...`) và mã đơn hàng COD. *(Trên canvas Figma dùng `JetBrains Mono` Medium làm đại diện hiển thị tương đương.)*
- **Hệ lưới & Bo góc:**
  - Desktop `1280px`: container `max-width: 1200px`, `12` cột, `gutter: 24px`, lề ngang `40px`, khoảng thở dọc giữa section `72px`.
  - Mobile `390px`: `4` cột, `gutter: 16px`, lề ngang `16px`, khoảng thở dọc giữa section `48px`.
  - Bo góc nhất quán: `8px` (button, input, tag), `16px` (product card, panel, ảnh giới thiệu), `24px` (Hero container, card tư vấn), `9999px` (chip lọc & pill nhỏ).

## 4. Đặc tả Chi tiết 6 Khu vực Giao diện (Component Specs)

### 4.1. Header 1 Tầng Duy nhất (`height: 72px` Desktop / `64px` Mobile, Sticky)
- Gộp Topbar + Nav 2 tầng cũ thành 1 thanh gọn duy nhất nền `rgba(250, 250, 247, 0.92)` (`backdrop-filter: blur(12px)`), viền đáy `1px solid rgba(44, 33, 29, 0.08)`.
- **Trái:** Logo tròn nguyên bản `logo_tramhuong_thanhhang.png` (`44×44px`) đặt trực tiếp trên nền sáng + tên thương hiệu `Trầm Hương Thanh Hằng`.
- **Giữa:** 4 mục điều hướng gọn (`Trang chủ`, `Sản phẩm`, `Về chúng tôi`, `Liên hệ`); trạng thái active tối giản bằng chữ đậm `#1F1916` + gạch chân mảnh `2px` màu `#2C211D`.
- **Phải:** Nút/ô tìm kiếm tối giản (`36px`–`200px`) + nút **Giỏ hàng** WooCommerce có badge số lượng nền `#2C211D` chữ trắng `#FFFFFF`. Địa chỉ showroom và giờ mở cửa chuyển gọn xuống Hero và Footer.

### 4.2. Hero Section (Khung bo `24px`, `max-width: 1200px`)
- Bố cục `2` cột cân đối, không thêm chữ đè lên ảnh:
  - **Cột trái (`5` cột, nền `#F2EDE4`, padding `48px`):** Nhãn phụ nhỏ (`Showroom 64 Cộng Hòa · TP.HCM`, màu `#8F1D18`), 1 tiêu đề `H1` ngắn gọn (*"Tinh hoa trầm Việt – Giá trị vượt thời gian"*), mô tả tối đa 2 dòng (`#635750`), cụm 2 nút: nút chính `#2C211D` (`Khám phá sản phẩm`) và nút viền `#8C827A` (`Đăng ký tư vấn`).
  - **Cột phải (`7` cột):** Ảnh chụp tủ trưng bày showroom thực tế tại `64 Cộng Hòa` sắc nét, phủ kín khung phải.

### 4.3. Danh mục & Thẻ Sản phẩm WooCommerce (`Product Card`)
- Thanh lọc nhanh `7` nhóm sản phẩm dạng chip tối giản (`rounded-full`, nền `#F2EDE4`, hover `#EAE3D7`, chip đang chọn `#2C211D` chữ `#FFFFFF`): `Tất cả`, `Nhang trầm`, `Chuỗi hạt trầm`, `Cây cảnh trầm`, `Lư xông trầm`, `Trầm hút thuốc`, `Tượng Phật trầm`, `Tử đàn & Gỗ sưa`.
- Đặt **1 dòng thông báo nhỏ, lịch sự ngay đầu danh mục**: *"Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án."* (không lặp lại câu này trên từng thẻ sản phẩm).
- **Card sản phẩm (`#FFFFFF`, `border-radius: 16px`, hairline `1px solid rgba(44, 33, 29, 0.08)`, `hover translateY(-2px)`):**
  - Ảnh vuông `1:1` thoáng sạch, góc trên phải gắn tag nhỏ mã `SP-...` (`ui-monospace`, nền `rgba(250, 250, 247, 0.92)`, chữ `#2C211D`).
  - Dưới ảnh chỉ có tối đa `3` lớp thông tin: **Nhóm hàng** (`12px`, `#635750`) → **Tên sản phẩm** (`16px` SemiBold, `#1F1916`, tối đa 2 dòng) → **Giá bán** (`17px` Bold, `#1F1916`) + nút `Thêm vào giỏ` (`#2C211D` chữ `#FFFFFF`, `border-radius: 8px`).

### 4.4. Khối "Về chúng tôi"
- Bố cục `2` cột cân xứng trên nền `#FAFAF7`: cột trái là ảnh showroom thực tế bo góc `16px`; cột phải là nội dung súc tích về `7` nhóm sản phẩm trầm hương & gỗ quý kèm `3` điểm nhấn ngắn gọn (*Nguồn trầm tuyển chọn*, *7 nhóm sản phẩm đa dạng*, *Showroom 64 Cộng Hòa · Mở cửa cả tuần*). Không chèn mục Tin tức.

### 4.5. Khối "Đăng Ký Tư Vấn Theo Yêu Cầu" (Đồng bộ `<iframe>` Odoo 18 `/lead-form-wp`)
- Đặt trong section nền `#F2EDE4` (`padding: 72px 0` desktop / `48px 0` mobile), bên trong là 1 **card trắng `#FFFFFF` duy nhất (`max-width: 860px`, bo góc `24px`, padding `40px`)** căn giữa. Bỏ hoàn toàn nền tối, viền đỏ và họa tiết góc.
- Trang `/lead-form-wp` trên Odoo 18 ẩn hoàn toàn Header/Footer (`no_header=True`, `no_footer=True`) và áp stylesheet đồng bộ nền `#FFFFFF` (`transparent`), chữ `#1F1916`, ô nhập liệu nền `#FAFAF7`, viền `1px solid #8C827A`, cao `48px`, `font-size: 16px`, `border-radius: 8px`, nút gửi `#2C211D` chữ `#FFFFFF` — hòa nhập liền mạch, không lộ đường cắt hay viền kép của `<iframe>`.

### 4.6. Footer 3 Cột Tinh gọn (`#F2EDE4`)
- Nền `#F2EDE4` có đường phân cách trên `1px solid rgba(44, 33, 29, 0.08)`, khoảng thở `56px`:
  - **Cột 1 — Liên hệ & Giờ mở cửa:** `64 Cộng Hòa, Phường 4, Quận Tân Bình, TP. Hồ Chí Minh`, Hotline `0824.656.747`, Website `tramhuongthanhhang.com`, Giờ mở cửa thật (`Thứ 2 - Thứ 6: 9h - 18h | Thứ 7 - Chủ nhật: 9h - 17h`).
  - **Cột 2 — Dấu triện thương hiệu:** Logo tròn `logo_tramhuong_thanhhang.png` (`56×56px`) đặt trực tiếp trên `#F2EDE4` + `Trầm Hương Thanh Hằng` + bản quyền đồ án Nhóm 06 (`EC213.R12`).
  - **Cột 3 — Danh mục & Kết nối:** Lối tắt `7` nhóm sản phẩm trầm hương và liên kết Fanpage Facebook chính thức của cửa hàng.
