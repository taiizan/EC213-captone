---
system: Tram Huong Thanh Hang Web & Figma Design System
version: 2.0.0
source_reference: "https://tramhuongthanhhang.com/ (.scratch/wp-woo-a48/reference/)"
scope: WordPress + WooCommerce Storefront (A4.8) & Embedded Odoo 18 Lead Form (/lead-form-wp)
brand_assets:
  logo_local: ".scratch/wp-woo-a48/reference/logo_tramhuong_thanhhang.png"
  logo_origin_url: "https://tramhuongthanhhang.com/upload/photo/thien-tam-2-8170.png"
  logo_dimensions: "312x310"
  logo_motif: "Huy hiệu tròn đỏ son viền vàng kim, hoa sen vàng phía trên và dòng chữ CỬA HÀNG TRẦM HƯƠNG THANH HẰNG"
tokens:
  origin_extracted_hex:
    crimson_brand: "#CE160E"
    crimson_hover: "#9F120B"
    crimson_bright: "#E5101D"
    lotus_gold: "#D4A843"
    charcoal_canvas: "#2E2E2E"
    charcoal_card: "#1F1F1F"
    charcoal_nav: "#424242"
    hero_parchment: "#F6E7CB"
    muted_gray_legacy: "#B2B2B2"
  colors:
    primary: "#CE160E"
    primary_hover: "#9F120B"
    primary_soft_bg: "rgba(206, 22, 14, 0.14)"
    secondary_gold: "#D4A843"
    secondary_gold_light: "#F3D999"
    secondary_max_area_ratio: "10%"
    bg_dark_primary: "#242220"
    bg_dark_elevated: "#2E2B29"
    bg_dark_card: "#1B1918"
    bg_dark_nav: "#35312E"
    surface_warm_light: "#FAF5EC"
    card_light: "#FFFFFF"
    border_dark: "#463F3A"
    border_ornate_crimson: "rgba(206, 22, 14, 0.55)"
    border_light: "#E6DDD0"
    text_on_dark: "#F7F4EF"
    text_muted_on_dark: "#CFC7BE"
    text_accent_on_dark: "#FF5A52"
    text_on_light: "#221A15"
    text_muted_on_light: "#5F5248"
    error: "#FF6B63"
    success: "#3BA56B"
  typography:
    heading_font: "Plus Jakarta Sans"
    body_font: "Manrope"
    mono_font: "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"
    vietnamese_subset: true
    legacy_fonts_replaced:
      - "FzTheEntik (khó đọc dấu tiếng Việt ở cỡ nhỏ, thay bằng Plus Jakarta Sans Bold)"
      - "UTMAzuki (thay bằng Plus Jakarta Sans SemiBold)"
      - "MuliRegular / MuliBold (thay bằng Manrope 400-700)"
    scale:
      display_hero: { size: "2.5rem", line_height: "3.1rem", weight: 800, letter_spacing: "-0.01em" }
      h1_section: { size: "2rem", line_height: "2.5rem", weight: 700, letter_spacing: "-0.01em" }
      h2_block: { size: "1.5rem", line_height: "2rem", weight: 700 }
      h3_card: { size: "1.0625rem", line_height: "1.5rem", weight: 600 }
      body: { size: "1rem", line_height: "1.65rem", weight: 400 }
      nav_item: { size: "0.9375rem", line_height: "1.25rem", weight: 600 }
      caption: { size: "0.8125rem", line_height: "1.25rem", weight: 500 }
      mono_code: { size: "0.8125rem", line_height: "1.25rem", weight: 500 }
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
    card_padding: "18px"
  radius:
    control: "0.5rem"
    pill: "9999px"
    card: "0.75rem"
    panel: "1rem"
  elevation:
    card_dark: "0 10px 28px rgba(0, 0, 0, 0.28)"
    card_hover: "0 14px 34px rgba(0, 0, 0, 0.42)"
---

# DESIGN.md — Hệ thống Thiết kế Giao diện Trầm Hương Thanh Hằng (Chuẩn hóa từ `tramhuongthanhhang.com`)

> **Phạm vi áp dụng:** Dùng cho bộ Frame Figma và giao diện `WordPress + WooCommerce` cùng biểu mẫu nhúng Odoo 18 `/lead-form-wp` của hạng mục `A4.8`. Tài liệu báo cáo học thuật `.docx` của UIT vẫn giữ nguyên nền trắng, chữ đen, font `Times New Roman` theo `.agent/skills/uit-crm-style/SKILL.md`.

## 1. Đối chiếu Nhận diện Gốc (`tramhuongthanhhang.com`) & Hướng Chuẩn hóa Hiện đại

Khảo sát thực tế tại `https://tramhuongthanhhang.com/` (ảnh lưu trong `.scratch/wp-woo-a48/reference/`) cho thấy cửa hàng KHÔNG dùng giao diện nền trắng đơn thuần mà mang bản sắc **Á Đông Trầm Mặc – Đỏ Son & Vàng Sen trên nền Xám Than Ấm**:
- **Logo gốc (`logo_tramhuong_thanhhang.png`):** Huy hiệu tròn nền đỏ son đậm, viền vàng kim ánh kim, biểu tượng hoa sen vàng nở phía trên và cụm chữ vàng `CỬA HÀNG TRẦM HƯƠNG THANH HẰNG`.
- **Tông màu gốc trích xuất từ CSS thật:** Nền trang xám than `#2E2E2E`, thanh điều hướng `#424242`, nền thẻ sản phẩm đen trầm `#1F1F1F`, điểm nhấn chủ đạo Đỏ son `#CE160E` (hover `#9F120B`), chữ phụ `#B2B2B2`, kết hợp dải nền kem ánh vàng `#F6E7CB` trên Hero Banner chụp tủ trưng bày gỗ đỏ tại showroom `64 Cộng Hòa`.
- **Điểm hạn chế của web cũ cần khắc phục trong Design System mới:**
  1. *Độ tương phản chữ đỏ trên nền tối:* Web cũ dùng chữ `#CE160E` trực tiếp trên nền `#424242` / `#1F1F1F` (tỷ lệ tương phản chỉ `~2.4:1` đến `3.3:1`, hơi tối và mỏi mắt). **Chuẩn hóa:** Nút CTA vẫn dùng nền `#CE160E` với chữ trắng `#FFFFFF` (`5.7:1` đạt WCAG AA); nhưng với nhãn giá/trạng thái active trên nền tối sẽ dùng **Vàng sen sáng `#F3D999` / `#D4A843`** hoặc **Đỏ san hô sáng `#FF5A52`** kèm gạch chân `#CE160E` để đạt tương phản `>= 5.2:1`.
  2. *Font chữ trang trí khó đọc dấu tiếng Việt:* Web cũ dùng `FzTheEntik` và `UTMAzuki` bị dính dấu ở các tiêu đề tiếng Việt. **Chuẩn hóa:** Chuyển toàn bộ sang cặp `Plus Jakarta Sans` (tiêu đề sắc gọn, hiện đại) + `Manrope` (nội dung & biểu mẫu thoáng mắt) + `ui-monospace` (mã SKU `SP-...`).
  3. *Độ thoáng bố cục:* Tăng khoảng nghỉ dọc giữa các khối lên `72px`, thêm viền mảnh tinh tế `#463F3A` cho thẻ sản phẩm tối và làm rõ đường viền ô nhập liệu trong khung *"Đăng Ký Tư Vấn Theo Yêu Cầu"*.

## 2. Bảng Màu Chuẩn hóa (Normalized Brand Color Palette)

| Vai trò | Token | Mã HEX | Tương phản & Quy tắc sử dụng |
| :--- | :--- | :--- | :--- |
| **Brand Crimson (Primary)** | `colors.primary` | `#CE160E` | Màu đỏ son gốc của cửa hàng: dùng cho nền nút CTA chính (`Thêm vào giỏ`, `Đăng ký tư vấn`, nút tìm kiếm), chữ luôn là `#FFFFFF` (`5.7:1` AA). |
| **Crimson Hover** | `colors.primary_hover` | `#9F120B` | Màu hover gốc (`.cart-header:hover` trên web thật) cho mọi nút đỏ son. |
| **Lotus Gold (Secondary)** | `colors.secondary_gold` | `#D4A843` | Vàng hoa sen rút từ viền logo gốc (**`< 10%` diện tích**): dùng cho gạch chân active trên menu, huy hiệu số lượng giỏ hàng, họa tiết viền góc khung tư vấn và giá bán nổi bật trên nền tối (`7.8:1` AAA trên `#1B1918`). |
| **Dark Canvas (Page BG)** | `colors.bg_dark_primary` | `#242220` | Nền chính của trang chủ/danh mục (chuẩn hóa từ `#2E2E2E` sang xám than ấm pha sắc gỗ trầm để tôn ảnh sản phẩm). |
| **Elevated Section / Nav** | `colors.bg_dark_nav` | `#35312E` | Nền thanh Header điều hướng sticky và thanh ô tìm kiếm pill (chuẩn hóa từ `#424242`). |
| **Product Card Dark** | `colors.bg_dark_card` | `#1B1918` | Nền khối thông tin thẻ sản phẩm (chuẩn hóa từ `#1F1F1F`), đi kèm viền `1px solid #463F3A`. |
| **Hero Warm Parchment** | `colors.surface_warm_light` | `#FAF5EC` | Nền kem lụa ấm đối lập dùng cho vế thông tin trên Hero Banner và tùy chọn vùng Giỏ hàng/Thanh toán sáng rõ dễ đọc biểu mẫu địa chỉ. |
| **Text Primary on Dark** | `colors.text_on_dark` | `#F7F4EF` | Trắng ngà ấm cho tiêu đề mục, tên sản phẩm, liên kết menu (`14.5:1` AAA). |
| **Text Muted on Dark** | `colors.text_muted_on_dark` | `#CFC7BE` | Thay cho `#B2B2B2` của web cũ, nâng tương phản lên `9.8:1` cho đoạn giới thiệu, địa chỉ, giờ làm việc và chú thích *Giá giả định mô phỏng*. |
| **Semantic Status** | `error` / `success` | `#FF6B63` / `#3BA56B` | Cảnh báo lỗi nhập form và thông báo gửi yêu cầu tư vấn / đặt đơn COD thành công trên nền tối. |

## 3. Hệ thống Chữ viết Tiếng Việt & Lưới Bố cục

- **Heading (`Plus Jakarta Sans` 700–800):** Dùng cho tiêu đề các khối lớn (`Sản phẩm nổi bật`, `Giới thiệu về Trầm Hương Thanh Hằng`, `Đăng Ký Tư Vấn Theo Yêu Cầu`), tiêu đề Hero và tên sản phẩm. Hai bên tiêu đề khối chính giữ điểm nhấn đường kẻ mảnh đỏ–vàng lấy cảm hứng từ họa tiết vân mây (`aftit.png`) của web gốc nhưng vẽ bằng CSS/SVG tối giản, thanh thoát.
- **Body & Controls (`Manrope` 400–600):** Dùng cho thanh Topbar, menu điều hướng, mô tả thương hiệu, bảng giỏ hàng WooCommerce và toàn bộ trường nhập liệu bên trong `<iframe>` Odoo `/lead-form-wp`.
- **Business Code (`ui-monospace` 500):** Chỉ dùng riêng cho huy hiệu mã SKU (`SP-...`) trên thẻ sản phẩm và mã đơn hàng COD.
- **Hệ lưới:** Desktop `1280px` (khung nội dung `1200px`, `12` cột, `gutter 24px`); lưới *Sản phẩm nổi bật* và trang *Sản phẩm* hiển thị **3 hoặc 4 cột** thẻ vuông `1:1` cân đối (6 SKU mẫu xếp đẹp nhất ở lưới `3 cột × 2 hàng` thoáng rộng). Mobile `390px` (`4` cột, `gutter 16px`, xếp `1–2` thẻ/hàng).

## 4. Đặc tả Chi tiết Các Khối Giao diện Thực tế (Component Specs)

### 4.1. Topbar + Sticky Header Gọn Sạch
- **Topbar (`#242220`, cao `84px`):**
  - **Trái:** Logo tròn `logo_tramhuong_thanhhang.png` (`64×64px`) kèm cụm chữ thương hiệu **Trầm Hương Thanh Hằng** cho màn hình lớn.
  - **Giữa:** Ô tìm kiếm sản phẩm dáng viên thuốc (`border-radius: 9999px`, nền `#35312E`, viền `#463F3A`, nút kính lúp tròn màu đỏ son `#CE160E`).
  - **Phải:** Cụm địa chỉ showroom (`64 Cộng Hòa, Tân Bình / P. Tân Sơn Nhất, TP.HCM`) + cụm Hotline nổi bật kèm nút **Giỏ hàng WooCommerce** có badge tròn đếm số lượng nền vàng sen `#D4A843` (chữ đen đậm `#1B1918`).
- **Navigation Bar (`#35312E`, cao `52px`, sticky khi cuộn):**
  - Tinh gọn từ 8 mục dàn trải của web cũ xuống **4 mục điều hướng cốt lõi** + lối tắt giỏ hàng: `Trang chủ` – `Sản phẩm` (có bộ lọc nhanh theo nhóm hàng trầm hương) – `Về chúng tôi` – `Liên hệ`.
  - Trạng thái mặc định chữ `#F7F4EF`; trạng thái đang chọn/hover chuyển sang vàng sáng `#F3D999` kèm thanh gạch chân `2px` màu đỏ son `#CE160E` (thay vì chữ đỏ sẫm trên nền xám khó đọc như web cũ).

### 4.2. Hero Banner (Ảnh Showroom Thật + Khối Thông điệp Kem Vàng)
- Giữ đúng bố cục đôi đặc trưng trên `tramhuongthanhhang.com` (`01_header_hero.png`):
  - **Nửa trái (`7` cột):** Ảnh chụp không gian tủ gỗ trưng bày trầm hương thực tế tại showroom `64 Cộng Hòa` có lớp chuyển sắc mượt ở mép tiếp giáp.
  - **Nửa phải (`5` cột, nền kem lụa ấm `#FAF5EC` viền chỉ vàng `#D4A843`):** Tiêu đề đỏ trầm **TRẦM HƯƠNG THANH HẰNG**, câu định vị *"Tinh hoa trầm Việt – Giá trị vượt thời gian"*, địa chỉ showroom, hotline và thẻ viên thuốc ghi rõ giờ mở cửa thật: **`Thứ 2 - Thứ 6: 9h - 18h | Thứ 7 - Chủ nhật: 9h - 17h`**, kèm nút CTA `#CE160E` cuộn thẳng tới khu vực Sản phẩm / Đăng ký tư vấn.

### 4.3. Thẻ Sản phẩm WooCommerce trên Nền Trầm (`Product Card`)
- Kế thừa hình thức ảnh vuông `1:1` + đế thẻ tối `#1B1918` của web gốc (`02_featured_products.png`), nâng cấp trực tiếp cho luồng thương mại điện tử `A4.8`:
  - **Ảnh sản phẩm:** Tỷ lệ `1:1` sắc nét, bo góc trên `0.75rem`, gắn huy hiệu nhỏ góc trên phải hiển thị mã `SP-...` bằng `ui-monospace` (nền `rgba(27,25,24,0.82)`, chữ vàng `#F3D999`, viền mảnh `#D4A843`).
  - **Phần thông tin (`padding: 18px`):** Nhãn nhóm hàng màu `#CFC7BE` (`12px`), tên sản phẩm `Plus Jakarta Sans` SemiBold `17px` màu `#F7F4EF` (tối đa 2 dòng).
  - **Giá giả định mô phỏng & Nút mua COD:** Thay cho chữ `"Liên hệ"` tĩnh của web cũ, hiển thị mức giá bán định dạng `1.xxx.000 ₫` bằng màu vàng sen `#F3D999` (`Manrope` Bold `18px`) kèm dòng chú thích rõ `12px` màu `#CFC7BE` (*"Giá giả định mô phỏng đồ án"*), phía dưới là nút `"Thêm vào giỏ"` nền đỏ son `#CE160E` (hover `#9F120B`, chữ `#FFFFFF`, bo góc `0.5rem`).

### 4.4. Khối Giới thiệu Thương hiệu ("Về chúng tôi")
- Bố cục `2` cột cân xứng (`6` cột nội dung bên trái trên nền tối họa tiết chìm nhẹ – `6` cột ảnh showroom bên phải, tham chiếu `03_about_brand.png`):
  - Nhãn phụ `Giới thiệu về` (`#D4A843`), tiêu đề `TRẦM HƯƠNG THANH HẰNG` (`Plus Jakarta Sans` Bold, `#F7F4EF`), đoạn văn giới thiệu chuẩn xác về các dòng chuỗi hạt đeo tay, nhang trầm sạch, lư xông và trầm cảnh phong thủy màu `#CFC7BE` dễ đọc, kèm nút viền đỏ–vàng dẫn tới khu vực tư vấn.
- **Lưu ý lược bỏ:** Loại bỏ hoàn toàn khối *"Tin tức nổi bật"* nằm ngay dưới phần Giới thiệu của web cũ để giữ mạch trải nghiệm tập trung thẳng từ *Câu chuyện thương hiệu -> Đăng ký tư vấn CRM*.

### 4.5. Khối "Đăng Ký Tư Vấn Theo Yêu Cầu" (Nhúng `<iframe>` Odoo 18 Lead Form)
- Giữ đúng tinh thần chiếc khung viền đỏ góc hoa văn Á Đông nổi bật trên nền tối mờ (`04_consult_footer.png`, `max-width: 980px`, căn giữa):
  - Khung ngoài trên WordPress: nền `#1B1918` pha lớp phủ mờ, viền `1px solid rgba(206, 22, 14, 0.65)` kèm họa tiết góc mảnh màu `#CE160E` / `#D4A843`, tiêu đề căn giữa **`Đăng Ký Tư Vấn Theo Yêu Cầu`**.
  - Bên trong nhúng `<iframe src="https://odoo.tramhuongthanhhang.me/lead-form-wp?utm_source=Website_WP&utm_medium=iframe_consult">` (`width: 100%`, `border: 0`, `min-height: 360px`).
  - Trang `/lead-form-wp` trên Odoo 18 ẩn hoàn toàn Header/Footer mặc định và được style đồng bộ nền tối `#1B1918`:
    - **Hàng 1 (`3` cột ngang trên Desktop):** `Họ và tên *`, `Số điện thoại *`, `Email *`.
    - **Hàng 2 (`1–2` trường rộng):** Nhóm sản phẩm quan tâm (7 nhóm hàng trầm hương) + `Nội dung yêu cầu tư vấn` (ngân sách, mục đích quà biếu/thờ cúng/đeo phong thủy).
    - **Ô nhập liệu:** Nền `rgba(255, 255, 255, 0.08)`, viền `1px solid #574E47` (focus chuyển viền `#D4A843`), chữ `#F7F4EF`, placeholder `#BFB6AC`, bo góc `0.5rem`, cao `48px`.
    - **Nút gửi căn giữa:** **`ĐĂNG KÝ TƯ VẤN`** nền đỏ son `#CE160E` (hover `#9F120B`), viền mảnh trong màu vàng kim nhẹ, chữ trắng `#FFFFFF` đậm.

### 4.6. Footer 3 Cột & Giờ Làm việc Thật
- Nền xám than đậm `#1B1918` có đường phân cách trên `1px solid #35312E` (tham chiếu `04_consult_footer.png`):
  - **Cột 1 — `THÔNG TIN LIÊN HỆ`:** Địa chỉ showroom `64 Cộng Hòa` (ghi đồng nhất theo hồ sơ hệ thống), số điện thoại liên hệ, website, và cụm **Giờ làm việc thật**:
    - `Thứ 2 - Thứ 6: 9h - 18h`
    - `Thứ 7 - Chủ nhật: 9h - 17h`
  - **Cột 2 — Định danh trung tâm:** Logo + tiêu đề `CỬA HÀNG TRẦM HƯƠNG THANH HẰNG` màu `#F3D999` / `#CE160E`, đường kẻ trang trí mảnh và dòng bản quyền đồ án Nhóm 06 (`EC213.R12`).
  - **Cột 3 — Danh mục 7 Nhóm hàng & Kênh kết nối:** Liệt kê gọn lối tắt nhóm sản phẩm trầm hương và liên kết Fanpage Facebook chính thức của cửa hàng (bỏ danh sách `Chính sách hỗ trợ` rỗng của web cũ).
