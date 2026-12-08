# Kế hoạch Rà soát, Chuẩn hóa Odoo & Nâng cấp Toàn diện Chương 1 – Chương 2 (`Report - Nhóm 06.docx`)

- **Ngày lập:** 2026-12-07
- **Phạm vi:** Rà soát và sửa triệt để Chương 1 & Chương 2 (Nhóm 06 – Trầm Hương Thanh Hằng) đối chiếu Tiêu chí A4 (`TieuChi_DoAn_CRM_A4.docx`) và học hỏi điểm mạnh từ `Report-Nhom3.docx`. Dừng lại sau nghiệm thu để người dùng duyệt trước khi sang `TASK 3`.

## Phần A — 5 chỉnh sửa có kiểm soát trên Odoo (`crm_thanhhang`)
1. Xóa `[LAB-API]` trong `crm.lead` (id=24) và `res.partner` (id=52), giữ nguyên tuyệt đối 36 SKU, 18 KH (`KH-001`–`KH-018`), 21 cơ hội (`[CH-001]`–`[CH-021]`), 7 `sale.order`.
2. Phân quyền RBAC theo nguyên tắc quyền tối thiểu cho `uid=2` (Admin), `uid=6` (Sales Admin + Invoicing Billing), `uid=7` & `uid=8` (Sales User: All Documents + Contact Creation).
3. Chuẩn hóa `tz = Asia/Ho_Chi_Minh` cho cả 4 user; khóa `web.base.url = https://odoo.tramhuongthanhhang.me` và `web.base.url.freeze = True`.
4. Gán Team Leader `Ngụy Trọng Phúc` (`uid=7`) cho `Đội Kinh Doanh Sỉ & B2B`; bỏ dấu phẩy dư ở Lost Reason id=4 (`"Giá cao / Vượt ngân sách"`).
5. Cập nhật `audit_chuong2.py` (vẫn `STRICT READ-ONLY`) và chạy lại để xuất `chuong2_audit.json`.

## Phần B — 22 ảnh minh chứng Chương 2 (`output_baocao/screenshots/chuong2/`)
- Bổ sung: `02_ssl_connection_secure.png`, `05_timezone_asia_hcm.png`, `10_groups_record_rules.png`, `11_admin_my_profile_avatar_tz.png`, `12_gmail_smtp_test_success.png` (che password), `19_contacts_18_customers_list.png`, `21_opportunity_form_chatter_activities.png`, `22_sales_quotations_7_orders.png`.
- Chụp lại: `09_user_rbac_least_privilege.png`, `13_sales_teams_overview.png`, `16_lost_reasons_list.png`, `20_crm_pipeline_kanban_5_cols.png` (viewport `1860x980` không cắt cột 5).

## Phần C — Đồng bộ nội dung & Xuất `Report - Nhóm 06.docx`
- Chuẩn hóa tên `La Vi Nhân Tài` (không dấu ngã) trên mọi file.
- Đồng nhất 100% 6 phòng ban (4 vận hành CRM + 2 phối hợp) và RBAC giữa Chương 1 & Chương 2; vẽ lại `Hình 1.1`.
- Nâng cấp Chương 2 với cấu trúc Ưu/Nhược điểm (2.1), bổ sung mục 2.3.2 Múi giờ, đường dẫn `Bước 1 -> Bước 2`, giải thích cơ chế gán Stage theo Team, sửa trung thực mục 2.5, xóa sạch biến/code/debug (`cleanup_warnings`, `LAB-API`, `has_custom_avatar`, `use_leads_enabled`, `STRICT READ-ONLY`, `UID [`, ...).

## Phần D — Cổng nghiệm thu (`verification-before-completion`)
- Chạy `verify_ch1_ch2_overhaul.py`, `verify_task1.py`, `verify_task2.py` kiểm tra Zero-Leak, Odoo Live Audit, và kiểm tra 24 ảnh + số trang Word render (0 trang trắng).
