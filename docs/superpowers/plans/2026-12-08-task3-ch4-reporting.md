# TASK 3 (Chương 4 — Báo cáo và Phân tích Dữ liệu CRM/Sales) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Khai thác trực tiếp phân hệ Reporting của CRM và Sales trên Odoo 18 Community (`crm_thanhhang`) ở chế độ `STRICT READ-ONLY`, chụp đủ 8 biểu đồ (Bar, Line, Pie, Pivot), tạo trang chờ Chương 3 và nối `CHƯƠNG 4. BÁO CÁO VÀ PHÂN TÍCH DỮ LIỆU CRM` vào `output_baocao/Report - Nhóm 06.docx`.

**Architecture:** Dùng `ReadOnlyOdooClient` xuất số liệu tổng hợp đa chiều ra `chuong4_audit.json`, dùng Playwright Chromium (với route guard chặn mọi RPC đột biến) chụp 8 ảnh biểu đồ phân tích từ Odoo 18 Web UI, sau đó dựng `ch3_cost_clv_abc.py` (trang chờ) + `ch4_reporting.py` (đọc trực tiếp `chuong4_audit.json`, tuân thủ Style Guide 1.6) và cập nhật TOC/Danh mục hình ảnh qua Word COM.

**Tech Stack:** Python 3.11, JSON-RPC 2.0 (`urllib.request`), Playwright, Pillow, `python-docx`, Microsoft Word COM.

**Spec:** `c:\Users\NHAN TAI\odoo crm thanh hằng\TASK.md` (TASK 3 – Tiêu chí A4.6, Mục 1.6 Style Guide, Mục 3.1 Luật lắp ghép thứ tự Chương).

## Global Constraints
- Chế độ Odoo bắt buộc: `STRICT READ-ONLY` (chỉ gọi `version`, `authenticate`, `search_read`, `search_count`, `read`, `read_group`; 0 lệnh `create`, `write`, `unlink`, `copy`, `toggle_active`).
- Bảo toàn 100% dữ liệu thật: `36` SKU (`SP-...`), `18` KH (`KH-001`–`KH-018`), `21` cơ hội (`[CH-001]`–`[CH-021]`), `7` `sale.order`.
- Chuẩn văn phong Style Guide 1.6: câu ngắn 15–25 chữ, trực diện, tách gạch đầu dòng khi liệt kê từ 3 mục trở lên, 0 cụm từ "mùi AI", 0 biến kỹ thuật/debug, 0 từ cấm Nhóm 3/IELTS/Manufacturing/đặt cọc.
- Chuẩn Word UIT: A4 (`3.0/2.0/2.5/2.5 cm`), 100% `Times New Roman`, 0 brochure colors, `w:updateFields=true`, 0 trang trắng; `CHƯƠNG 3` là trang giữ chỗ trước `CHƯƠNG 4` để đánh số `Hình 4.1.` → `Hình 4.8.` chính xác.

## Review Focus
1. **Default Odoo Search Filters hiding records:** Mặc định `CRM → Reporting` bật `Active` (ẩn 3 Lost leads), còn `Sales → Reporting` bật `Sales Orders` (ẩn `Quotation` và `Quotation Sent`) và mặc định chọn Measure `Ordered Qty` thay vì `Total` VNĐ — nếu không gỡ đúng facet và đổi Measure thì số liệu ảnh sẽ lệch với `chuong4_audit.json`. Test kiểm tra: đối chiếu trực quan từng ảnh qua `read_file` + xác minh số liệu `Bảng 4.1–4.3` khớp `chuong4_audit.json`.
2. **Graph / Pivot rendering race (`Loading` or empty `<canvas>`):** Odoo Owl Graph/Pivot render bất đồng bộ sau khi bấm `Measures`/`Group By`. Test kiểm tra: chờ `.o_graph_renderer canvas` / `.o_pivot table` ổn định và kiểm tra dung lượng `> 10KB`, `stddev >= 5.0` trong `verify_task3.py`.
3. **Blank trailing page in `DANH MỤC HÌNH ẢNH`:** Khi tăng từ 24 lên 32 hình (`Hình 1.1–1.2`, `Hình 2.1–2.22`, `Hình 4.1–4.8`), Danh mục hình ảnh trải 2 trang và đoạn kết thúc/Section Break có thể rớt sang trang trắng lẻ. Test kiểm tra: Word COM `lastRenderedPageBreak` trong `verify_task1.py` báo `0 blank pages`.
4. **Caption sequence jump after Chapter 3 placeholder:** Nếu không có trang Chương 3 hoặc quên reset `SEQ Hình`, hình Chương 4 có thể nhảy thành `Hình 2.23.` hoặc `Hình 3.1.`. Test kiểm tra: regex `Hình 4\.1\.` → `Hình 4\.8\.` trong `verify_task3.py` và kiểm tra trực tiếp trường `SEQ Hình` trong `document.xml`.
5. **Hidden mutation during Playwright interaction:** Bấm filter/groupby trong Odoo UI không được kích hoạt bất kỳ RPC ghi/sửa/xóa nào. Test kiểm tra: `route_guard` chặn mọi method đột biến + `db_fingerprint` trước và sau trên Odoo live khớp 100%.

---

### Task 1: TDD Verification Script & Read-Only Audit (`audit_chuong4.py`)
**Files:**
- Create: `output_baocao/scripts/verify_task3.py`
- Create: `output_baocao/scripts/audit_chuong4.py`
- Output: `output_baocao/chuong4_audit.json`, `output_baocao/chuong4_rpc_log.json`

- [ ] **Step 1:** Viết `verify_task3.py` kiểm tra đủ `chuong4_audit.json`, `chuong4_rpc_log.json` (0 mutating RPC), `db_fingerprint` khớp Odoo live, 8 ảnh Chương 4 (`>10KB`, `>=1440x900`), cấu trúc Chương 3 giữ chỗ + Chương 4 (`4.1`–`4.5`), đủ `Hình 4.1.`–`Hình 4.8.`, và Zero-Leak + Style Check = 0.
- [ ] **Step 2:** Chạy `verify_task3.py` để xác nhận FAIL (RED).
- [ ] **Step 3:** Viết `audit_chuong4.py` truy vấn chỉ đọc `crm.lead`, `sale.order`, `sale.report`, `db_fingerprint` và chạy xuất `chuong4_audit.json`, `chuong4_rpc_log.json`.

### Task 2: Capture 8 Reporting Charts on Live Odoo 18 (`capture_chuong4_screenshots.py`)
**Files:**
- Create: `output_baocao/scripts/capture_chuong4_screenshots.py`
- Output: `output_baocao/screenshots/chuong4/01_crm_bar_stage_team.png` .. `08_sales_pivot_team_customer.png`, `manifest.json`

- [ ] **Step 1:** Chụp 8 ảnh (`>=1440x900`) đủ 4 dạng biểu đồ Bar, Pie, Line, Pivot trên `CRM → Reporting` & `Sales → Reporting` với `route_guard` chặn RPC ghi/sửa/xóa.
- [ ] **Step 2:** Dùng `read_file` kiểm tra trực quan toàn bộ 8 ảnh, đảm bảo rõ nhãn, đúng đơn vị tiền VNĐ, đúng phân nhóm và không dính `Loading`.

### Task 3: Chapter 3 Placeholder & Chapter 4 Reporting (`ch3_cost_clv_abc.py`, `ch4_reporting.py`)
**Files:**
- Create: `output_baocao/scripts/ch3_cost_clv_abc.py`
- Create: `output_baocao/scripts/ch4_reporting.py`
- Modify: `output_baocao/scripts/build_report.py`

- [ ] **Step 1:** Tạo `ch3_cost_clv_abc.py` (trang giữ chỗ Chương 3).
- [ ] **Step 2:** Tạo `ch4_reporting.py` với mục `4.1`–`4.5`, bảng số liệu `Bảng 4.1`–`4.3` đọc từ `chuong4_audit.json`, `Hình 4.1.`–`Hình 4.8.` và nhận xét quản trị chuẩn Style Guide 1.6.
- [ ] **Step 3:** Đăng ký `build_ch3_cost_clv_abc` và `build_ch4_reporting` vào `build_report.py`.

### Task 4: Build DOCX, Update Word COM & Final Verification (`verification-before-completion`)
**Files:**
- Modify: `output_baocao/scripts/verify_style_overhaul.py` (mở rộng kiểm tra Chương 1–4 và 32 hình)
- Modify: `TASK.md` (đánh dấu `[x]` vào `TASK 3`)

- [ ] **Step 1:** Chạy `build_report.py`, cập nhật TOC/Danh mục hình ảnh qua Word COM (`Open` -> `Repaginate` -> `Update` -> `Save` -> `Close` -> `Quit`), chạy `finalize_docx_package` và đồng bộ `Report-Nhom06.docx`.
- [ ] **Step 2:** Xử lý nếu phát sinh trang trắng sau `DANH MỤC HÌNH ẢNH`.
- [ ] **Step 3:** Chạy `verify_task3.py` & `verify_style_overhaul.py` đạt exit code `0`, đánh dấu `[x]` vào `TASK 3` trong `TASK.md` và báo cáo kết quả nghiệm thu.
