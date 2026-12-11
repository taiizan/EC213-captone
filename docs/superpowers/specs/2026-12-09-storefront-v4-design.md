# Thiết kế Nâng cấp Website Trầm Hương Thanh Hằng (Storefront v4.0 — Heritage E-Commerce)

**Ngày:** 2026-12-09  
**Phạm vi:** Theme WordPress + WooCommerce `wp-theme/th-storefront-child/` và hệ thống Design Tokens `DESIGN.md` (v4.0.0)  
**Tham chiếu:** Bố cục e-commerce theo nhóm hàng từ `tramhuongkyanh.com` · Typography từ `tramhuongthinhvuong.vn` · Bảng màu 4 sắc người dùng chỉ định (`#8F1D18`, `#FAFAF7`, `#235789`, `#FE621D`) · Kho ảnh thật `Hinh_Anh_SanPham_Goc/` & `Hinh_Anh_SanPham_ToiUu/`.

---

## 1. Mục tiêu & Lý do (Intent & Why)
Nâng cấp storefront WooCommerce hiện tại từ phong cách landing tối giản 1 kệ sản phẩm sang một **cửa hàng thương mại điện tử trầm hương đa tầng, có chiều sâu thị giác và bản sắc Á Đông rõ nét**, giúp khách hàng:
- Nhận diện ngay thương hiệu **TRẦM HƯƠNG THANH HẰNG** với kiểu chữ cổ điển sang trọng (như Trầm Hương Thịnh Vượng) trên bảng màu *Đỏ Son Mài (`#8F1D18`) – Sứ Trắng Ngà (`#FAFAF7`) – Men Lam (`#235789`) – Lửa Trầm (`#FE621D`)*.
- Duyệt nhanh 7 nhóm sản phẩm trầm hương & gỗ quý theo cấu trúc cửa hàng chuyên ngành (như Trầm Hương Kỳ Anh) bằng hình ảnh thật sắc nét lấy trực tiếp từ kho ảnh của đồ án.

## 2. Phạm vi, Phi mục tiêu & Rào chắn (Goals, Non-Goals, Constraints)
- **Goals:**
  1. Thiết lập kiến trúc Design Tokens 3 tầng (`Primitive -> Semantic -> Component`) trong `DESIGN.md` v4.0 và `assets/css/th-storefront.css`.
  2. Áp dụng hệ font 3 lớp kiểu Thịnh Vượng: `Cormorant Garamond` (hoặc `Playfair Display`) viết hoa có chân cho tên cửa hàng & tiêu đề mục + `Dancing Script` cho slogan/eyebrow viết tay + `Manrope` cho văn bản, điều hướng, giá bán & biểu mẫu.
  3. Tái cấu trúc `header.php`, `front-page.php`, `woocommerce/archive-product.php`, `footer.php` theo bố cục e-commerce Kỳ Anh (Header 2 tầng có thanh danh mục `#8F1D18`, Hero Banner + Sidebar danh mục nhanh, Dải cam kết 4 cột, Lưới 7 danh mục có ảnh thật, các Kệ sản phẩm chia theo nhóm hàng chủ lực, Về chúng tôi 64 Cộng Hòa, Form tư vấn Odoo `/lead-form-wp`, Footer 3 cột).
  4. Chuẩn hóa & tối ưu bộ ảnh đại diện danh mục và banner Hero từ `Hinh_Anh_SanPham_Goc/` & `Hinh_Anh_SanPham_ToiUu/` đưa vào `wp-theme/th-storefront-child/assets/images/` (WebP/JPG nhẹ, rõ nét, không sửa ảnh gốc).
- **Non-Goals (Không làm):**
  - Không thay đổi cấu trúc bảng dữ liệu WooCommerce, không sửa 36 SKU hay giá bán hiện có.
  - Không động vào `docker-compose.yml` hay dữ liệu CRM Odoo 18 (`crm_thanhhang`).
  - Không thêm tính năng ngoài phạm vi đồ án (không thêm cổng thanh toán online, không thêm mục Tin tức/Blog giả, không thêm Zalo OA).
- **Anti-Goals / Constraints (Bắt buộc giữ nguyên):**
  - Giữ nguyên 100% cơ chế giỏ hàng AJAX WooCommerce, thanh toán COD (`VND`), Webhook bắn đơn về Odoo 18 và khung nhúng `<iframe>` `/lead-form-wp` (tiêu chí A4.8).
  - Không dùng `#FE621D` làm nền mảng lớn hoặc nền cho chữ trắng kích thước nhỏ (tránh rớt tương phản WCAG AA); chỉ dùng làm micro-accent (`< 5%` diện tích) với chữ đậm hoặc viền/chấm trạng thái.
  - Mọi `<input>`, `<select>`, `<textarea>` giữ `font-size >= 16px` và `min-height: 48px`.

---

## 3. Các Phương án Đã Cân nhắc (Approaches)
1. **Phương án A — E-Commerce Heritage Storefront chuẩn Kỳ Anh + Font Thịnh Vượng (Đã chọn):** Tái cấu trúc hoàn chỉnh trang chủ & header 2 tầng có thanh danh mục `#8F1D18`, lưới 7 danh mục có ảnh thật và nhiều kệ sản phẩm theo nhóm hàng, kết hợp đầy đủ 3 tầng Design Tokens và hệ font Serif + Dancing Script. *Lý do chọn:* Đáp ứng trọn vẹn cả 3 yêu cầu (bố cục Kỳ Anh, font Thịnh Vượng, khai thác tối đa kho ảnh đồ án) và nâng tầm thẩm mỹ đồ án.
2. **Phương án B — Skin & Typography Upgrade trên khung cũ (Loại):** Giữ nguyên layout 1 kệ 6 sản phẩm hiện có, chỉ đổi màu và font. *Lý do loại:* Không thể hiện được cấu trúc danh mục & kệ sản phẩm nhiều nhóm hàng đặc trưng của `tramhuongkyanh.com`.

---

## 4. Hệ thống Design Tokens 3 Tầng (Design System v4.0.0)

### 4.1. Primitive Tokens (Raw Values)
```css
/* Palette người dùng chỉ định */
--p-berry-700: #8F1D18;       /* Crushed Berry (Locked Primary) */
--p-berry-800: #721511;       /* Hover / Deep Crimson */
--p-berry-900: #540F0C;       /* Dark Footer / Active Press */
--p-berry-50:  #FBF2F1;       /* Tinted Soft Berry */

--p-porcelain-50:  #FAFAF7;   /* Porcelain (Locked Canvas) */
--p-porcelain-100: #F3EFEA;   /* Subtle Warm Surface */
--p-porcelain-200: #E8E1D9;   /* Subtle Hover / Hairline Base */
--p-white:         #FFFFFF;

--p-baltic-700: #235789;      /* Baltic Blue (Trust & Secondary) */
--p-baltic-800: #1B446B;      /* Baltic Hover */
--p-baltic-50:  #EEF4FA;      /* Soft Baltic Surface */

--p-blaze-500: #FE621D;       /* Blaze Orange (Micro-Accent) */
--p-blaze-700: #C84409;       /* Accessible Dark Blaze for Text */
--p-blaze-50:  #FFF3EC;       /* Soft Blaze Badge Tint */

--p-ink-900: #1F1715;         /* Primary Text (16.5:1 on Porcelain) */
--p-ink-600: #5E524C;         /* Secondary Text (6.9:1 on Porcelain) */
--p-ink-400: #8C8079;         /* Control Border (>= 3.4:1) */
```

### 4.2. Semantic Tokens (60-30-10 Rule)
- `--th-bg-canvas: var(--p-porcelain-50);` (`#FAFAF7` — 60% không gian nền)
- `--th-surface-card: var(--p-white);` (`#FFFFFF`)
- `--th-surface-subtle: var(--p-porcelain-100);` (`#F3EFEA`)
- `--th-primary: var(--p-berry-700);` (`#8F1D18` — 30% màu thương hiệu)
- `--th-primary-hover: var(--p-berry-800);` (`#721511`)
- `--th-secondary: var(--p-baltic-700);` (`#235789` — trust, policy, outline buttons, info icons)
- `--th-accent-spark: var(--p-blaze-500);` (`#FE621D` — `< 5%`, badge nổi bật, dot active, border nhấn)
- `--th-text-primary: var(--p-ink-900);` / `--th-text-secondary: var(--p-ink-600);`

### 4.3. Typography Tokens (Phong cách Trầm Hương Thịnh Vượng)
- **Display / Store Brand & Section Headings (`--th-font-display`):** `'Cormorant Garamond', 'Times New Roman', Georgia, serif` (Weight `600`, `700`; tên cửa hàng & tiêu đề mục viết hoa `text-transform: uppercase`, `letter-spacing: 0.04em`).
- **Script Accent (`--th-font-script`):** `'Dancing Script', cursive` (Weight `600`, `700`; dùng tiết chế cho câu dẫn / eyebrow mềm mại như *"Tinh hoa trầm Việt"*, *"Giới thiệu về chúng tôi"*, *"Gợi ý theo nhu cầu"*).
- **UI & Body (`--th-font-body`):** `'Manrope', system-ui, sans-serif` (Weight `400–700`; dùng cho thanh điều hướng, tên sản phẩm, giá bán, mô tả, giỏ hàng và toàn bộ form).
- **SKU / Code (`--th-font-mono`):** `ui-monospace, SFMono-Regular, Menlo, monospace`.

---

## 5. Kiến trúc Giao diện & Khai thác Ảnh Đồ án

### 5.1. Header 2 Tầng Tinh Gọn (Chuẩn E-Commerce Kỳ Anh)
- **Tầng 1 (Top Utility + Brand Bar, nền `#FAFAF7`, cao `76px` Desktop):**
  - Trái: Logo dấu triện tròn `logo-thanh-hang.png` (`48×48px`) + Tên thương hiệu `TRẦM HƯƠNG THANH HẰNG` bằng `Cormorant Garamond` Bold viết hoa màu `#8F1D18`, kèm dòng phụ nhỏ `64 Cộng Hòa · Tân Bình`.
  - Giữa: Thanh tìm kiếm sản phẩm rộng thoáng (`max-width: 420px`, viền `#8C8079`, nút tìm `#8F1D18`).
  - Phải: Nút Hotline `0824.656.747` (accent `#235789`) + Nút Giỏ hàng COD (`#8F1D18`, badge số lượng chấm nhấn `#FE621D`).
- **Tầng 2 (Category Navigation Bar, nền `#8F1D18`, chữ trắng `#FFFFFF`, cao `46px` Desktop, sticky):**
  - Mục `Trang chủ`, 7 nhóm sản phẩm thật (`Chuỗi hạt trầm`, `Nhang trầm`, `Lư xông trầm`, `Tử đàn & Gỗ sưa`, `Cây cảnh trầm`, `Tượng Phật trầm`, `Trầm hút thuốc`), và `Liên hệ`.
  - Mobile (`< 960px`): Gọn về 1 thanh `64px` + popover tìm kiếm & menu danh mục đầy đủ 7 nhóm.

### 5.2. Cấu trúc 7 Khối Trang Chủ (`front-page.php`)
1. **Hero Showcase (2 cột kiểu Kỳ Anh: Sidebar Danh mục 260px + Hero Slider 3 Slide):**
   - Sidebar trái (Desktop): Khung trắng viền mảnh liệt kê 7 nhóm sản phẩm có số lượng SKU thật + lối tắt *"Xem tất cả 36 sản phẩm"*.
   - Phải: Slider 3 slide dùng ảnh showroom thật & ảnh sản phẩm gốc chất lượng cao (`hero-showroom.jpg`, `hero-vong-tram.jpg` từ `Hinh_Anh_SanPham_Goc/vong-tram-thien-nhien-khuc-mix-vang.png`, `hero-nhang-tram.jpg` từ `Hinh_Anh_SanPham_Goc/nhang-khong-tam-hop-go.png`).
2. **Dải Cam Kết 4 Cột (Trust Strip — Accent `#235789` Baltic Blue):**
   - *Trầm hương tự nhiên 100%* · *Giao hàng COD toàn quốc* · *Thử mùi tại 64 Cộng Hòa* · *Tư vấn chọn quà 1-1 trong ngày*.
3. **Khối "Danh Mục Sản Phẩm Trầm Hương" (Lưới 7 thẻ danh mục có ảnh thật):**
   - Mỗi thẻ hiển thị ảnh sản phẩm tối ưu từ kho ảnh đồ án (`assets/images/categories/cat-*.jpg`), tên nhóm hàng, số lượng SKU và mũi tên khám phá.
   - Bản đồ ảnh nguồn cho 7 danh mục (copy & tối ưu kích thước `600×600px` từ dự án, không đụng file gốc):
     - `chuoi-hat-tram` ← `Hinh_Anh_SanPham_Goc/vong-108-hat-mv01.png`
     - `nhang-tram` ← `Hinh_Anh_SanPham_Goc/nhang-thap-do.png`
     - `lu-xong-tram` ← `Hinh_Anh_SanPham_ToiUu/prod-41.jpg`
     - `tu-dan-go-sua` ← `Hinh_Anh_SanPham_ToiUu/prod-46.jpg`
     - `cay-canh-tram` ← `Hinh_Anh_SanPham_Goc/cay-canh-tram-de-ban-trung-bay.jpg`
     - `tuong-phat-tram` ← `Hinh_Anh_SanPham_ToiUu/prod-37.jpg`
     - `tram-hut-thuoc` ← `Hinh_Anh_SanPham_Goc/tram-huong-mieng-tm01.jpg`
4. **Kệ "Sản Phẩm Nổi Bật" (6 SKU chủ lực) + Các Kệ Sản Phẩm Theo Nhóm Hàng (kiểu `tramhuongkyanh.com`):**
   - Kệ 1: **Sản Phẩm Nổi Bật** (6 SKU `menu_order 1..6`, gắn badge nhỏ *Nổi bật* dùng accent `#FE621D` tiết chế).
   - Kệ 2: **Chuỗi Hạt Trầm & Gỗ Quý** (lấy tối đa 4–8 SKU từ `chuoi-hat-tram` + `tu-dan-go-sua`, tiêu đề Serif viết hoa + đường gạch nhấn `#8F1D18` + nút *"Xem tất cả →"*).
   - Kệ 3: **Nhang Trầm Hương Sạch** (lấy SKU từ `nhang-tram`).
   - Kệ 4: **Lư Xông, Cây Cảnh & Tượng Trầm** (lấy SKU từ `lu-xong-tram`, `cay-canh-tram`, `tuong-phat-tram`).
   - Dòng lưu ý ngắn lịch sự đặt 1 lần ở đầu khu sản phẩm: *"Giá bán hiển thị là giá giả định mô phỏng phục vụ đồ án."*
5. **Khối "Về Chúng Tôi" (Cửa hàng 64 Cộng Hòa):**
   - Ảnh showroom thật `about-showroom.jpg` + câu dẫn `Dancing Script` *"– Giới thiệu về chúng tôi –"* + tiêu đề `Cormorant Garamond` `TRẦM HƯƠNG THANH HẰNG` + 3 chỉ số (`36+ Sản phẩm`, `7 Nhóm hàng`, `100% Tự nhiên`) dùng sắc `#8F1D18` / `#235789`.
6. **Khối "Đăng Ký Tư Vấn" (`template-parts/consult-card.php` + `/lead-form-wp`):**
   - Card trắng trên nền `#F3EFEA`, giữ nguyên `<iframe>` nối Odoo 18, đồng bộ tiêu đề Serif & đường viền nhấn `#8F1D18`.
7. **Footer 3 Cột (`footer.php`):**
   - Nền `#540F0C` / `#8F1D18` đậm sang trọng (hoặc nền `#F3EFEA` có dải viền trên `#8F1D18` — **chốt dùng nền `#F3EFEA` viền trên 3px `#8F1D18`** để giữ độ sáng thoáng và tôn dấu triện logo tròn đỏ trên nền sáng theo nguyên tắc `logo_rule`).

---

## 6. Quyết định Kỹ thuật Giao cho Bước Triển khai (Left to Builder)
- Tối ưu ảnh bằng Python `Pillow` (resize `960×640` cho Hero slide, `600×600` cho 7 ảnh danh mục, chất lượng JPEG 86, progressive) đặt trong `wp-theme/th-storefront-child/assets/images/`.
- Giữ nguyên toàn bộ hook AJAX WooCommerce (`add_to_cart_button`, `ajax_add_to_cart`, mini-cart fragments) và kiểm tra thực tế trên Docker WordPress (`http://localhost:8080`) ở cả Desktop `1280px` và Mobile `390px`.
- Cập nhật `DESIGN.md` lên `v4.0.0` đồng bộ 100% với CSS tokens mới.
