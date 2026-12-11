# Design System: Trầm Hương Thanh Hằng — Contemporary Vietnamese Incense Atelier

> Tài liệu chuẩn hóa theo hệ kỹ năng `taste-design`, `frontend-design`, `design-system` (3 tầng token), `ui-ux-pro-max` và `gsap-core` / `ScrollTrigger`. Mục tiêu là tạo một bản thiết kế độc lập hoàn toàn (`web_redesign_concept/`) để thẩm định trực quan trước khi đưa lên WordPress.

---

## 1. Visual Theme & Atmosphere
- **Concept:** Contemporary Vietnamese Incense Atelier (Tĩnh Lặng · Sơn Mài · Trưng Bày Bảo Tàng).
- **Density / Variance / Motion:** Art-Gallery Balanced (Density 5/10), Asymmetric Lookbook (Variance 7/10), Fluid GSAP + Spring Motion (Motion 6/10).
- **Signature Treatment:**
  - Nền giấy dó sáng ấm (`#FAFAF7`) làm không gian trưng bày chủ đạo (60%), nhấn bằng đỏ sơn mài (`#8F1D18`) đúng vai trò CTA và giá trị thương hiệu, kết hợp một dải tối tương phản Gỗ Trầm Obsidian (`#1C1614` + điểm nhấn `#C49354`) cho câu chuyện Cửa hàng 64 Cộng Hòa.
  - Hero bất đối xứng **Inline Image Typography** (ảnh vân trầm bo mềm lồng trong tiêu đề `Cormorant Garamond`) đi kèm đúng **1 CTA chính** và khung Lookbook 3 góc nhìn.
  - Khám phá 7 nhóm hàng bằng **Interactive Editorial Lookbook** (rê chuột/chạm để xem trước ảnh khổ lớn theo từng nhóm hàng thật) nối thẳng tới bộ sưu tập 36 SKU tương tác thật + Ngăn kéo Giỏ hàng trượt (Cart Drawer) + Thanh toán VietQR MB Bank.

---

## 2. Color Palette & Functional Roles (3-Layer Token Model)

### Layer 1 — Primitive Tokens
- **Porcelain Cream** (`#FAFAF7`): Nền giấy dó chính.
- **Warm Rice-Paper** (`#F3EFEA`): Nền bề mặt phụ, khung ảnh sản phẩm.
- **Stone Sand** (`#E6DFD5`): Đường viền ấm và nền hover tinh tế.
- **Gallery White** (`#FFFFFF`): Bề mặt thẻ nổi, modal Quick-View, ngăn kéo giỏ hàng.
- **Lacquer Berry** (`#8F1D18`) / Deep (`#721511`, `#540F0C`): Đỏ sơn mài nhận diện thương hiệu.
- **Obsidian Agarwood** (`#1C1614`): Nền tối cho duy nhất dải Không gian Atelier 64 Cộng Hòa (tuyệt đối không dùng `#000000`).
- **Aged Brass Gold** (`#C49354`): Vàng trầm ấm chỉ dùng cho chỉ mục nhỏ & đường nét trên nền tối Obsidian.
- **Baltic Slate** (`#235789`) / Wash (`#EEF4FA`): Màu tin cậy cho khối chuyển khoản VietQR MB Bank và hotline.
- **Kiln Ink** (`#1F1715`) & **Warm Ash** (`#5E524C`): Chữ chính và chữ phụ (tỷ lệ tương phản WCAG AA > 7:1 trên nền sáng).

---

## 3. Typography Rules
- **Display Font:** `Cormorant Garamond` (`500`, `600`, `700`, italic) — dùng cho tiêu đề nghệ thuật (`clamp()`, `letter-spacing: -0.02em`, không ép viết hoa toàn bộ nhãn nhỏ, tránh dùng làm chữ nội dung dài).
- **Body & UI Font:** `Be Vietnam Pro` (`400`, `500`, `600`, `700`) — đọc tiếng Việt sắc nét, giữ độ dài đoạn văn `<= 62ch`, `tabular-nums` cho toàn bộ đơn giá VND, mã SKU và số tài khoản.
- **Banned Typography:** Không dùng `Inter`, `Times New Roman`, `Georgia`, không bôi đậm/màu tách 1 chữ vô cớ trong tiêu đề, không dùng emoji làm icon.

---

## 4. Component Stylings & Motion
- **Navigation Header:** Liquid Glass cố định (`72px`), 4 liên kết ngắn gọn + mở Tìm kiếm & Giỏ hàng trượt (`>= 44px` tap target).
- **Buttons:** CTA chính đỏ sơn mài bo mềm (`10px`), đổ bóng ấm cùng tông, lún nhẹ `-1px / +1px` khi nhấn; không dùng neon glow.
- **Product Cards:** Ảnh `1:1` trên nền đá ấm `#F3EFEA`, tối đa 2 đường metadata (nhóm hàng + tên 2 dòng) + giá + nút chọn nhanh/thêm giỏ; bỏ nghiêng 3D gây méo cạnh.
- **Motion:** Dùng **GSAP 3 + ScrollTrigger** với `gsap.matchMedia()` — đúng 1 chuỗi choreography mở màn Hero và stagger nhẹ cho lưới 36 sản phẩm; hoàn toàn tự vô hiệu hóa khi bật `prefers-reduced-motion: reduce`.

---

## 5. Anti-Patterns Enforced
- Không lặp khuôn `3-4 thẻ giống hệt nhau` dàn hàng ngang cho mọi section.
- Không chữ trắng nền mờ thiếu tương phản, không tràn ngang ở `390px / 768px / 1024px / 1440px`.
- Không dùng số liệu bịa đặt (chỉ hiển thị đúng 36 sản phẩm, 7 nhóm hàng và thông tin thật của Trầm Hương Thanh Hằng).
