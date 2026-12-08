# Handoff — Trạng thái Dự án Nhóm 06 (Trầm Hương Thanh Hằng)

**Cập nhật:** 2026-12-08
**Phạm vi phiên vừa rồi:** Redesign toàn bộ hệ thống thiết kế storefront `A4.8` sang **`DESIGN.md` v3.0.0 (Modern Eastern Minimalism – Light Mode)** theo **Phương án A** (chưa chạm vào `addons/`, Docker WordPress hay `output_baocao/`).

## 1. Các việc đã hoàn tất
- **Nâng cấp `DESIGN.md` lên `v3.0.0`** và đồng bộ `.scratch/wp-woo-a48/PRD.md`, `issues/02-wp-ui-from-figma.md`, `issues/03-odoo-leadform-iframe-and-woo-webhook.md`.
- **Khởi tạo bộ CSS & QWeb mẫu v3.0.0** tại `.scratch/wp-woo-a48/theme-v3/`:
  - `th-storefront.css` (WordPress + WooCommerce Light Mode, Header 1 tầng `72px` glassmorphic, Hero bo `24px`, 7 chip lọc, Product Card 3 lớp, khối Về chúng tôi + 3 điểm nhấn, card tư vấn `860px` trên nền `#F2EDE4`, Footer 3 cột, responsive `1280px`/`768px`/`390px`, `focus-visible` halo, `prefers-reduced-motion`).
  - `lead-form-wp.css` & `lead-form-wp-template.xml` (Odoo 18 `/lead-form-wp`, `no_header=True`, `no_footer=True`, nền `#FFFFFF` liền mạch card WordPress, input `16px` cao `48px`, nút `#2C211D`).
- **Thiết kế lại Figma trên Page `v3.0 – Light Minimal (1280 & 390)` (`10:467`)** trong file `O5nb4ixZrTOrHMSpJUdqnt` (giữ Page `0:1` v2.0 để đối chiếu trước/sau):
  - Tạo Variable Collection `TH Tokens v3.0` (`VariableCollectionId:12:467`), Text/Effect Styles `v3/*`, thư viện `00_ThuVien_v3_Light` (`12:531`) với logo tròn nguyên bản `logo_tramhuong_thanhhang.png`.
  - Dựng đủ **6 Frame** (`01_TrangChu_1280` `13:482`, `02_SanPham_Woo_1280` `13:685`, `03_LienHe_iFrame_1280` `13:857`, `01_TrangChu_390` `14:768`, `02_SanPham_Woo_390` `14:943`, `03_LienHe_iFrame_390` `14:1076`).

## 2. File đã tạo / chỉnh sửa trên workspace
- Sửa: `DESIGN.md` (`v3.0.0`), `.scratch/wp-woo-a48/PRD.md`, `.scratch/wp-woo-a48/issues/02-wp-ui-from-figma.md`, `.scratch/wp-woo-a48/issues/03-odoo-leadform-iframe-and-woo-webhook.md`, `.scratch/wp-woo-a48/FIGMA_LINKS.md`, `.scratch/handoff.md`
- Tạo mới:
  - `.scratch/wp-woo-a48/theme-v3/th-storefront.css`
  - `.scratch/wp-woo-a48/theme-v3/lead-form-wp.css`
  - `.scratch/wp-woo-a48/theme-v3/lead-form-wp-template.xml`

## 3. Kết quả kiểm chứng gần nhất
- **Figma Audit (`use_figma`):** `0` node dùng `Inter`; `0` text tràn khung; tỷ lệ diện tích `#B58B3B` thực đo `0%`–`0.0139%` (`< 5%`); đã xóa node upload logo tạm `11:467`.
- **Kiểm tra trực quan (`get_screenshot` 2 lượt cho cả 6 Frame):** Đã phát hiện và sửa triệt để 3 lỗi (độ rộng HUG cho chip lọc và button, giãn khoảng cách Header Mobile `390px`, mở rộng chiều ngang `FILL` cho tiêu đề trang Mobile), sau sửa cả 6 screenshot đạt chuẩn không cắt/tràn chữ.
- **WCAG & Zero-Leak (`verify_v3.py`):** `14/14` cặp màu/viền đạt chuẩn WCAG AA & 1.4.11 (`wcag_fail=0`); `0` từ cấm trên toàn bộ `10` file (`leaks=0`).

## 4. Bước tiếp theo cho phiên kế tiếp
1. Người dùng mở duyệt `6` Frame v3.0 trong `.scratch/wp-woo-a48/FIGMA_LINKS.md`.
2. Sau khi duyệt: xác nhận đã backup `.zip` DB `crm_thanhhang`, rồi chép `lead-form-wp.css` & `lead-form-wp-template.xml` vào module `addons/th_crm_social_webhook/` (Issue `03`) và dựng `docker-compose.wp.yml` nạp `th-storefront.css` (Issue `01` → `02` → `04`).
3. Bổ sung ảnh thật cho `SP-TP-001` (*Tượng Phật gỗ trầm 15 cm*) khi nhập sản phẩm lên WooCommerce.
