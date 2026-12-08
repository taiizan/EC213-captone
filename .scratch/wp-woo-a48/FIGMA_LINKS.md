# Liên kết Figma & Đặc tả Triển khai A4.8 (`TramHuongThanhHang - A4.8 Redesign`)

- **Figma File:** [TramHuongThanhHang - A4.8 Redesign](https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign)
- **File Key:** `O5nb4ixZrTOrHMSpJUdqnt`
- **Tài khoản sở hữu:** `La Vi Nhân Tài` (`24521546@gm.uit.edu.vn`) — Team `Tài La Vi Nhân's team`

---

## 1. Bản Hiện hành — `v3.0 – Light Minimal (1280 & 390)` (Page `10:467`)
- **Link Page v3.0:** https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=10-467
- **Hệ chuẩn áp dụng:** `DESIGN.md` **v3.0.0** (*Modern Eastern Minimalism – Light Mode*)

| Tên Frame / Thư viện | Kích thước (`W × H`) | Node ID | Link mở trực tiếp trên Figma |
| :--- | :---: | :---: | :--- |
| **`01_TrangChu_1280`** (Desktop) | `1280 × 3540` | `13:482` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=13-482 |
| **`02_SanPham_Woo_1280`** (Desktop) | `1280 × 1554` | `13:685` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=13-685 |
| **`03_LienHe_iFrame_1280`** (Desktop) | `1280 × 1185` | `13:857` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=13-857 |
| **`01_TrangChu_390`** (Mobile) | `390 × 3546` | `14:768` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=14-768 |
| **`02_SanPham_Woo_390`** (Mobile) | `390 × 1738` | `14:943` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=14-943 |
| **`03_LienHe_iFrame_390`** (Mobile) | `390 × 1378` | `14:1076` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=14-1076 |
| **`00_ThuVien_v3_Light`** (Components) | — | `12:531` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=12-531 |

### Tóm tắt Tokens, Kiểm tra Tương phản & Tài sản v3.0.0
- **Variable Collection `TH Tokens v3.0`** (`VariableCollectionId:12:467`, mode `Light`):
  - `bg/canvas`: `#FAFAF7` | `surface/card`: `#FFFFFF` | `surface/subtle`: `#F2EDE4` (`#EAE3D7` hover)
  - `brand/primary`: `#2C211D` (`#42322C` hover) | `brand/crimson`: `#8F1D18` | `brand/gold`: `#B58B3B` (`0.0042%`–`0.0139%` diện tích thực đo trên Frame `< 5%`)
  - `text/primary`: `#1F1916` (`16.61:1` trên `#FAFAF7`) | `text/secondary`: `#635750` (`6.67:1` trên `#FAFAF7`, `6.98:1` trên `#FFFFFF`)
  - `border/control`: `#8C827A` (`3.59:1` trên `#FAFAF7`, `3.76:1` trên `#FFFFFF` — đạt WCAG 1.4.11 `>= 3:1`)
  - `state/success`: `#2E7D52` (`5.03:1`) | `state/error`: `#B42318` (`6.57:1`)
  - `Typography`: `Plus Jakarta Sans` (Heading 600–700), `Manrope` (Body/UI 400–600; input `16px`), `ui-monospace` (canvas Figma hiển thị bằng `JetBrains Mono` Medium).
- **Logo nguyên bản:** `.scratch/wp-woo-a48/reference/logo_tramhuong_thanhhang.png` đặt trực tiếp lên nền sáng `#FAFAF7` / `#F2EDE4` (`44×44px` Header Desktop, `34×34px` Header Mobile, `56×56px` Footer Desktop).
- **6 SKU thật từ `SanPham_TH.xlsx` & ảnh (`Hinh_Anh_SanPham_ToiUu/`):**
  - `SP-CH-010` — Vòng Tay Trầm Nam Bọc Vàng 18K (12 mm) · `7.900.000 ₫` (`prod-20.jpg`)
  - `SP-CH-004` — Chuỗi trầm mẫu 108 hạt 6 mm · `1.150.000 ₫` (`prod-23.jpg`)
  - `SP-NT-001` — Nhang cây trầm 100 g · `120.000 ₫` (`prod-03.jpg`)
  - `SP-LX-002` — Lư Điện Xông Trầm 1 (Gốm chỉnh nhiệt) · `690.000 ₫` (`prod-42.jpg`)
  - `SP-CC-001` — Cảnh gỗ trầm trưng bày 20 cm · `3.500.000 ₫` (`prod-34.jpg`)
  - `SP-TP-001` — Tượng Phật gỗ trầm 15 cm · `4.500.000 ₫` (khung giữ chỗ `#F2EDE4`)
- **Bộ CSS & QWeb nguồn v3.0 (Phương án A):** Lưu tại `.scratch/wp-woo-a48/theme-v3/` (`th-storefront.css`, `lead-form-wp.css`, `lead-form-wp-template.xml`).

---

## 2. Bản Lưu trữ Đối chiếu Trước/Sau — `Desktop 1440 – A4.8` (v2.0 Dark Mode, Page `0:1`)
*(Giữ nguyên trên Figma để đối chiếu khi cần)*

| Tên Frame | Node ID | Link |
| :--- | :---: | :--- |
| `01_TrangChu` (v2.0) | `7:14` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=7-14 |
| `02_SanPham_Woo` (v2.0) | `7:271` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=7-271 |
| `03_LienHe_iFrame` (v2.0) | `7:489` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=7-489 |
| `00_ThuVien_Component` (v2.0) | `3:64` | https://www.figma.com/design/O5nb4ixZrTOrHMSpJUdqnt/TramHuongThanhHang---A4.8-Redesign?node-id=3-64 |
