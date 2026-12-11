---
system: Tram Huong Thanh Hang Web & Design System
version: 4.0.0
aesthetic: "Vietnamese Heritage E-Commerce – Crushed Berry, Porcelain & Baltic Blue"
source_reference: "Layout: tramhuongkyanh.com | Typography: tramhuongthinhvuong.vn | Brand Assets: Hinh_Anh_SanPham_Goc & Hinh_Anh_SanPham_ToiUu"
scope: WordPress + WooCommerce Storefront (A4.8) & Embedded Odoo 18 Lead Form (/lead-form-wp)
brand_assets:
  logo_local: ".scratch/wp-woo-a48/reference/logo_tramhuong_thanhhang.png"
  logo_dimensions: "312x310"
  logo_rule: "Giữ nguyên bản huy hiệu tròn đỏ son viền vàng kim, hoa sen vàng phía trên; đặt trực tiếp trên nền sáng #FAFAF7 hoặc #F3EFEA như dấu triện thương hiệu"
tokens:
  primitive:
    berry_700: "#8F1D18"
    berry_800: "#721511"
    berry_900: "#540F0C"
    berry_50: "#FBF2F1"
    porcelain_50: "#FAFAF7"
    porcelain_100: "#F3EFEA"
    porcelain_200: "#E8E1D9"
    white: "#FFFFFF"
    baltic_700: "#235789"
    baltic_800: "#1B446B"
    baltic_50: "#EEF4FA"
    blaze_500: "#FE621D"
    blaze_700: "#C84409"
    blaze_50: "#FFF3EC"
    ink_900: "#1F1715"
    ink_600: "#5E524C"
    ink_400: "#8C8079"
  colors:
    bg_canvas: "#FAFAF7"
    surface_card: "#FFFFFF"
    surface_subtle: "#F3EFEA"
    surface_subtle_hover: "#E8E1D9"
    primary: "#8F1D18"
    primary_hover: "#721511"
    on_primary: "#FFFFFF"
    secondary_trust: "#235789"
    secondary_trust_hover: "#1B446B"
    accent_spark: "#FE621D"
    accent_spark_text: "#C84409"
    accent_spark_max_area_ratio: "5%"
    text_primary: "#1F1715"
    text_secondary: "#5E524C"
    hairline_border: "rgba(31, 23, 21, 0.09)"
    control_border: "#8C8079"
    focus_border: "#8F1D18"
    focus_halo: "0 0 0 3px rgba(143, 29, 24, 0.16)"
    header_glass_bg: "rgba(250, 250, 247, 0.96)"
    sku_badge_bg: "rgba(250, 250, 247, 0.94)"
    success: "#2E7D52"
    error: "#B42318"
  typography:
    display_font: "Lora"
    script_font: "Lora Italic"
    body_font: "Lora"
    mono_font: "ui-monospace, SFMono-Regular, Menlo, monospace"
    vietnamese_subset: true
    input_min_font_size: "16px"
    scale:
      display_hero: { size: "2.5rem", line_height: "1.14", weight: 700, letter_spacing: "0.02em", transform: "uppercase" }
      h1_section: { size: "2rem", line_height: "1.22", weight: 700, letter_spacing: "0.03em", transform: "uppercase" }
      h2_shelf: { size: "1.625rem", line_height: "1.25", weight: 700, letter_spacing: "0.03em", transform: "uppercase" }
      script_eyebrow: { size: "1.375rem", line_height: "1.25", weight: 600 }
      h3_card: { size: "0.975rem", line_height: "1.45", weight: 600 }
      price: { size: "1.0625rem", line_height: "1.35", weight: 700 }
      body: { size: "1rem", line_height: "1.65", weight: 400 }
      nav_item: { size: "0.9375rem", line_height: "1.3", weight: 600 }
      control_input: { size: "1rem", line_height: "1.5", weight: 400 }
      caption: { size: "0.8125rem", line_height: "1.4", weight: 500 }
      mono_code: { size: "0.75rem", line_height: "1.35", weight: 500 }
  grid:
    desktop:
      viewport_width: "1280px"
      max_container: "1280px"
      columns: 12
      gutter: "24px"
      margin: "32px"
    mobile:
      viewport_width: "390px"
      columns: 4
      gutter: "16px"
      margin: "16px"
  spacing:
    section_py_desktop: "64px"
    section_py_mobile: "44px"
    card_padding: "16px"
    header_top_height_desktop: "76px"
    header_catbar_height_desktop: "46px"
    header_height_mobile: "64px"
    control_height: "48px"
  radius:
    control: "8px"
    card: "14px"
    hero_or_form: "20px"
    pill: "9999px"
  elevation:
    card_rest: "0 4px 18px -2px rgba(31, 23, 21, 0.06)"
    card_hover: "0 14px 32px -6px rgba(143, 29, 24, 0.14)"
  motion:
    transition_card: "transform 220ms cubic-bezier(0.22, 1, 0.36, 1), box-shadow 220ms ease"
    card_hover_translate_y: "-3px"
    reduced_motion: "@media (prefers-reduced-motion: reduce)"
---

# DESIGN.md — Hệ thống Thiết kế Trầm Hương Thanh Hằng (v4.0.0 — Vietnamese Heritage E-Commerce)

> **Phạm vi áp dụng:** Giao diện `WordPress + WooCommerce` (`wp-theme/th-storefront-child/`, tiêu chí `A4.8`) và trang nhúng Odoo 18 `/lead-form-wp`. Tài liệu báo cáo học thuật `.docx` của UIT giữ nguyên khổ A4, nền trắng, chữ đen, font `Times New Roman` theo `.agent/skills/uit-crm-style/SKILL.md`.

## 1. Triết lý Thẩm mỹ & Kiến trúc Token 3 Tầng

Phiên bản `v4.0.0` kết hợp **bố cục thương mại điện tử trầm hương theo nhóm hàng** (tham chiếu `tramhuongkyanh.com`), **nghệ thuật chữ viết cổ điển sang trọng** (tham chiếu `tramhuongthinhvuong.vn`) và **bảng màu di sản 4 sắc** theo tỷ lệ **60–30–10**:

- **60% Nền Sứ Trắng Ngà (`#FAFAF7` Porcelain) & Thẻ trắng (`#FFFFFF`):** Giữ không gian sáng thoáng, làm nổi bật vân gỗ trầm tự nhiên, nhang sạch và dấu triện logo tròn đỏ.
- **30% Đỏ Son Mài (`#8F1D18` Crushed Berry):** Màu chủ đạo thương hiệu cho thanh danh mục 7 nhóm hàng, nút CTA chính, đường viền nhấn tiêu đề kệ sản phẩm và giá bán.
- **10% Xanh Men Lam (`#235789` Baltic Blue) & Cam Lửa Trầm (`#FE621D` Blaze Orange):**
  - `#235789` dùng cho dải cam kết tin cậy, nút hotline, nút phụ và biểu tượng thông tin.
  - `#FE621D` khóa chặt **`< 5%` diện tích**, chỉ dùng làm điểm nhấn vi mô (badge *Nổi bật* trên nền tint `#FFF3EC` chữ `#C84409`, chấm trạng thái giỏ hàng, thanh tiến độ).

## 2. Bảng Màu Chuẩn hóa WCAG AA / AAA

| Vai trò | Semantic Token | Giá trị | Tương phản & Quy tắc sử dụng |
| :--- | :--- | :--- | :--- |
| **Page Canvas** | `--th-bg-canvas` | `#FAFAF7` | Nền chính toàn trang (Porcelain). |
| **Card / Panel** | `--th-surface-card` | `#FFFFFF` | Thẻ sản phẩm, sidebar danh mục, mini-cart và card form tư vấn. |
| **Subtle Surface** | `--th-surface-subtle` | `#F3EFEA` | Dải nền phụ, khung ảnh sản phẩm, nền Footer và khu vực tư vấn. |
| **Primary Brand** | `--th-primary` | `#8F1D18` | Thanh danh mục, nút CTA chính (`#721511` khi hover), giá bán (`7.9:1` AAA trên `#FAFAF7`, chữ `#FFFFFF` đạt `7.7:1`). |
| **Secondary Trust** | `--th-secondary` | `#235789` | Dải cam kết 4 cột, Hotline `0824.656.747`, nút phụ và liên kết tin cậy (`7.1:1` AAA trên `#FAFAF7`). |
| **Micro-Accent Spark** | `--th-accent-spark` | `#FE621D` | `< 5%` diện tích: chấm báo số giỏ hàng, viền/thanh nhấn nhỏ; chữ badge dùng `#C84409` trên `#FFF3EC` (`5.3:1` AA+). |
| **Text Primary** | `--th-text-primary` | `#1F1715` | Tiêu đề, tên sản phẩm, văn bản chính (`16.5:1` AAA trên `#FAFAF7`). |
| **Text Secondary** | `--th-text-secondary` | `#5E524C` | Mô tả phụ, nhãn nhóm hàng, breadcrumb, giờ mở cửa (`6.9:1` AA+). |
| **Control Border** | `--th-control-border` | `#8C8079` | Viền `<input>`, `<select>`, `<textarea>` (`3.4:1` WCAG 1.4.11). Focus chuyển `#8F1D18` + halo `rgba(143, 29, 24, 0.16)`. |

## 3. Hệ thống Chữ viết Tiếng Việt (Kiểu Trầm Hương Thịnh Vượng)

- **Display & Section Headings (`Cormorant Garamond` 600–700, viết hoa `uppercase`):** Dùng cho tên cửa hàng `TRẦM HƯƠNG THANH HẰNG`, tiêu đề Hero và tiêu đề các kệ danh mục.
- **Script Accent (`Dancing Script` 600–700):** Dùng tiết chế cho dòng dẫn mềm mại phía trên tiêu đề mục (*"– Giới thiệu về chúng tôi –"*, *"Tinh hoa trầm Việt"*).
- **Body & UI Controls (`Manrope` 400–700):** Dùng cho menu, tên sản phẩm, giá bán, mô tả và biểu mẫu (`input` tối thiểu `16px`, cao `48px`).
- **Business Code (`ui-monospace`):** Mã SKU (`SP-...`) và mã đơn COD.

## 4. Đặc tả 7 Khu vực Giao diện (Storefront v4.0)

1. **Header 2 Tầng (`header.php`):** Tầng trên nền `#FAFAF7` (`76px`) gồm Logo `48×48` + tên thương hiệu Serif `#8F1D18` + tìm kiếm + Hotline `#235789` + Giỏ hàng `#8F1D18` (badge `#FE621D`). Tầng dưới thanh danh mục `#8F1D18` (`46px`, sticky) liệt kê `Trang chủ`, 7 nhóm hàng thật và `Liên hệ`.
2. **Hero Showcase + Sidebar Danh mục (`front-page.php`):** Sidebar trái `260px` (Desktop) liệt kê 7 nhóm hàng có số lượng SKU; bên phải là Hero Slider 3 slide dùng ảnh showroom thật và ảnh độ phân giải cao từ `Hinh_Anh_SanPham_Goc/`.
3. **Dải Cam Kết 4 Cột:** Nền `#FFFFFF` viền mảnh, biểu tượng & viền nhấn `#235789` (*Trầm hương tự nhiên 100%*, *Giao hàng COD toàn quốc*, *Thử mùi tại 64 Cộng Hòa*, *Tư vấn 1-1 trong ngày*).
4. **Lưới 7 Danh Mục Có Ảnh Thật:** 7 thẻ vuông bo góc hiển thị ảnh đại diện tối ưu từ kho ảnh đồ án (`assets/images/categories/cat-*.jpg`) + số lượng SKU.
5. **Kệ Sản Phẩm Nổi Bật & 3 Kệ Theo Nhóm Hàng:** Kệ *Sản phẩm nổi bật* (6 SKU gắn badge *Nổi bật*) + 3 kệ theo nhóm (*Chuỗi Hạt Trầm & Gỗ Quý*, *Nhang Trầm Hương Sạch*, *Lư Xông, Cây Cảnh & Tượng Trầm*). Đặt 1 dòng lưu ý lịch sự ở đầu khu sản phẩm về giá giả định mô phỏng.
6. **Về Chúng Tôi & Form Tư Vấn Odoo `/lead-form-wp`:** Giữ nguyên luồng `<iframe>` nối Odoo 18, đồng bộ nút gửi và viền focus theo `#8F1D18`.
7. **Footer 3 Cột (`#F3EFEA`, viền trên `3px solid #8F1D18`):** Bảo toàn dấu triện logo tròn đỏ trên nền sáng, thông tin cửa hàng `64 Cộng Hòa`, hotline `0824.656.747`, 7 nhóm hàng và Fanpage Facebook.
