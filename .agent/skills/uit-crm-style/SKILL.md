---
name: uit-crm-style
description: Use when drafting, editing, reviewing, or verifying UIT academic CRM report chapters, supplementary DOCX deliverables, or Odoo 18 screenshot checklists for Nhóm 06 (Trầm Hương Thanh Hằng) across TASK 4 to TASK 8.
---

# UIT Academic CRM Style & Odoo 18 Checklist (Nhóm 06)

Chuẩn viết báo cáo và kiểm thử cho đề tài **Triển khai hệ thống CRM cho Cơ sở kinh doanh Trầm Hương Thanh Hằng** (`Odoo 18 Community`, lớp `EC213.R12`). Toàn bộ tài liệu `.docx` xuất bằng `report_core.py` (khổ A4, lề `3.0 / 2.0 / 2.5 / 2.5 cm`, font `Times New Roman`, nội dung `13pt` giãn dòng `1.3`, nền trắng sạch, đánh số trang từ `CHƯƠNG 1`).

---

## Trục 1 — Văn phong & Khuôn mẫu Bố cục

Viết ngắn gọn, trực diện như sinh viên CNTT trình bày đồ án thực tế (`Report-Nhom3.docx`), áp dụng triệt để kỹ năng `/humanizer` (`0` gạch nối `—` trang trí, `0` bôi đậm giữa câu vô cớ, dùng `->` cho đường dẫn menu).

### 3 Khuôn mẫu trình bày bắt buộc

- **Mục lục bám sát `Report-Nhom3.docx`:**
  - `CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI` (`1.1. Lý do chọn đề tài` tổng quát -> `1.2. Mục tiêu` -> `1.3. Các công cụ` -> `1.4. Giới thiệu công cụ`: `Odoo là gì?`, `Ưu điểm`, `Nhược điểm`). Không đưa chi tiết số nhà/SĐT/SKU/bảng phòng ban rườm rà.
  - `CHƯƠNG 2. CÀI ĐẶT VÀ CẤU HÌNH ODOO` (`2.1` -> `2.10` khớp Nhóm 3, bỏ các bảng kiểm kê SKU/KH/User; chỉ giữ 1 bảng 2 cột đơn giản cho 5 Stages ở `2.8.2`, bù lại chụp **đầy đủ ảnh thao tác từng bước** cho mọi mục).
  - `CHƯƠNG 3. QUẢN LÝ CHI PHÍ` (`3.1. Quản lý Chi phí`, `3.2. CLV (Customer Lifetime Values)`, `3.3. ABC (Activity-based Costing)` gọn súc tích theo mô hình hóa trên Odoo).
  - `CHƯƠNG 4. BÁO CÁO` (`4.1. Báo cáo theo Sales Team`, `4.2. Báo cáo theo tháng`, `4.3. Báo cáo theo kênh Marketing...`, `4.4. Báo cáo theo lý do thất bại`, bỏ bảng số liệu dài, giữ ảnh biểu đồ thật minh họa).
- **Khuôn mẫu A (Mục cấu hình / kỹ thuật — Ch2, Ch5, API/Webhook):**
  1. `1–2` câu khái niệm ngắn.
  2. Đường dẫn thực hiện từng bước (`Bước 1:`, `Bước 2:`...) với ký hiệu `->`.
  3. Từ `3` trường cấu hình trở lên -> tách gạch đầu dòng `Tên trường: Giải thích ngắn gọn` (plain text).
  4. Chèn ảnh chụp thật (`Hình X.Y. Tên hình`) có đánh số tự động qua `SEQ Hình`.
- **Khuôn mẫu B (Tài liệu Module A4.9, Đề xuất A4.10 & Đặc tả BPMN A4.3.1):**
  - **Module A4.9 & Đề xuất A4.10:** Đi theo mạch `Vấn đề / Câu hỏi quản trị -> Giải pháp -> Cơ chế vận hành (1-2-3-4) / Danh sách Field -> Ảnh kết quả thật`.
  - **Đặc tả BPMN A4.3.1:** Đúng format `QuyTrinhTuyenSinh-Nhom3.docx` (`1. Mục tiêu`, `2. Phạm vi`, `3. Vai trò các bên`, `4. Đầu vào / Đầu ra`, `Bước 1 -> Bước 5` kèm Gateway) trước khi vẽ/xuất `.bpmn` chuẩn Camunda Platform 7.

### Anti-patterns từ tài liệu tham khảo CẤM sao chép

- Không để lỗi caption `Hình ..` chưa đánh số hoặc nhầm `Heading 3` cho câu văn xuôi.
- Không viết Chương 3 & Chương 4 chỉ có lý thuyết suông (bắt buộc có bảng số liệu thật & ảnh biểu đồ).
- Không bỏ sót luồng **WooCommerce** ở Chương 5.
- **Cấm cụm từ sáo rỗng ("mùi AI") & dấu vết debug:** `vận hành trơn tru`, `đồng bộ tuyệt đối`, `phân tách rạch ròi`, `khác biệt hóa`, `mang tính chiến lược`, `phương pháp tiếp cận toàn diện`, `tối ưu hóa sâu`, `cleanup_warnings`, `LAB-API`, `STRICT READ-ONLY`.
- **Zero-Leak (0 kết quả trong toàn bộ XML):** Cấm mọi tên riêng/chuyên ngành tài liệu mẫu cũ (`IELTS`, `Nhóm 3`, `Hoàng Phương Nhật Nam`, `signatureofyouth`, `EC213.Q12`, `Outlook`, `Entra`, `Exchange Online`, `học viên`, `tuyển sinh`, `khóa học`) và các khái niệm ngoài phạm vi (`Manufacturing`, `BOM`, `MRP`, `gia công`, `xâu chuỗi`, `đặt cọc`).

---

## Trục 2 — Khác biệt Công nghệ Bắt buộc (`Odoo 18 Community` vs `Odoo 19`)

| Hạng mục | Hệ thống mẫu tham khảo (Odoo 19) | Bắt buộc cho Nhóm 06 (Odoo 18 Community) |
| :--- | :--- | :--- |
| **Khám phá API (`A4.7`)** | Dùng `Odoo Runtime Doc` (`/doc`) | **Odoo 18 KHÔNG có `/doc`.** Phải hướng dẫn tra cứu Model/Field/Method bằng **Developer Mode** (`Settings → Technical → Database Structure → Models`, `View Metadata`) kết hợp tài liệu External API. |
| **Giao thức gọi API (`A4.7`)** | REST `/json/2/` của Odoo 19 | Dùng **JSON-RPC** (`POST /jsonrpc`) hoặc **XML-RPC** (`/xmlrpc/2/common`, `/xmlrpc/2/object`) xác thực bằng **`API Key`** qua Postman/Python. Kèm **Bảng tổng hợp 4 API cá nhân không trùng Model** (`crm.lead`, `sale.order`, `res.partner`, `product.template`). |
| **Webhook (`A4.7`)** | `Automation Rules` (`On webhook`) | Kết hợp **Automation Rules** (`base_automation`, Trigger `External → On webhook`, mẹo `Target Record: model.search([], limit=1)`, `Execute Code`, bật `Log Calls`) **và** HTTP Controller trong `addons` (`POST /api/th/webhook/wp-lead`, `POST /api/th/webhook/woo-order` có kiểm tra header `X-TH-Webhook-Token`). |
| **Hạ tầng & Phạm vi** | SaaS/Nginx/Certbot/Outlook | Giữ cố định **Docker Compose + PostgreSQL 16 + Cloudflare Named Tunnel HTTPS (`https://odoo.tramhuongthanhhang.me`) + Gmail SMTP App Password**. Mô hình **thương mại thuần túy** 7 nhóm trầm hương & gỗ quý, không thu tạm ứng trước, ghi chú ngắn *giá giả định mô phỏng*. |

---

## Trục 3 — Chuẩn Cấu hình & Bộ ảnh "Ăn điểm" (`TASK 4 → TASK 7`)

### `TASK 4` — Quy trình CRM Nhóm BPMN (`A4.3.1`)
- File `output_baocao/QuyTrinhNhom/`: `.bpmn` 2.0 mở được trên Camunda Modeler Desktop (Pool ngoài `Khách hàng`; Pool chính `Trầm Hương Thanh Hằng` gồm 3 Lanes: `Marketing & Tiếp nhận Lead`, `Kinh doanh`, `CSKH`), ảnh `.png` xuất từ Camunda, và đặc tả `.docx` theo Khuôn mẫu C + ảnh chụp màn hình vận hành thực tế trên Odoo 18.

### `TASK 5` — Chi phí ABC, CLV (`A4.5`) & Module Báo cáo (`A4.9.2`)
- **Chương 3 (`Report-Nhom06.docx`):** Trình bày gọn công thức ABC & CLV như mẫu chuẩn + **BẮT BUỘC** có bảng tính thật từ `21` cơ hội, `23` activities và `7` đơn bán cho **3 phân khúc** (`Khách sỉ / Đại lý`, `Khách lẻ VIP`, `Khách lẻ`).
- **Tài liệu `Module-Reporting-Nhom_06.docx`:**
  - Mở đầu bằng `2–3` câu hỏi quản trị ngắn (ví dụ: Phân khúc khách hàng nào mang lại lợi nhuận ròng & CLV cao nhất? Đội kinh doanh / Nhân viên nào đang tốn nhiều chi phí tư vấn ABC nhất?).
  - Bộ ảnh bắt buộc:
    1. Thẻ `Module Info` của `th_crm_abc_clv_report` (`version 18.0.1.0.0`, `LGPL-3`).
    2. **Góc nhìn 1 — Theo Phân khúc khách hàng:** đủ 3 ảnh `List (có progressbar/badge biên lợi nhuận)` + `Pivot` + `Graph`.
    3. **Góc nhìn 2 — Theo Đội kinh doanh / Nhân viên:** đủ 3 ảnh `List` + `Pivot` + `Graph`.
    4. Bản in báo cáo **QWeb PDF** chạy thật.

### `TASK 6` — Module Chức năng (`A4.9.1`), API & Webhook (`A4.7`), WordPress/WooCommerce (`A4.8`)
- **Tài liệu `Module-TramHuongCRM-Nhom_06.docx`:**
  - Chụp thẻ `Module Info` của `th_crm_social_webhook` (`18.0.1.0.0`, `LGPL-3`).
  - Giao diện `crm.lead` tích hợp trực tiếp **Tab Lịch sử tương tác MXH**, **nút thao tác / đồng bộ**, và **huy hiệu màu trạng thái độ nóng Lead** (`Nóng / Ấm / Lạnh` theo điểm `0–100`).
  - Liệt kê từng field mới bằng gạch đầu dòng ngắn `Tên field: Mô tả`.
  - Nếu có luồng gửi mail thông báo/chăm sóc tự động → chụp **ảnh email nhận thật trong hộp thư Gmail**.
- **Tài liệu `TimHieuAPIVaWebhook-Nhom06.docx`:**
  - Phần API: Developer Mode + JSON-RPC/XML-RPC + API Key + Bảng tổng hợp `4` Model cá nhân.
  - Phần Webhook: Bắt buộc đủ **4 lớp ảnh** cho kịch bản thử nghiệm: (1) Request `200 OK` trên Postman, (2) Request lỗi `4xx/500`, (3) Bản ghi mới tạo thành công trên Odoo UI, (4) Màn hình `Webhook Logs` (`Log Calls`).
- **Chương 5 (`Report-Nhom06.docx`):**
  - Bắt buộc đủ **2 vế**: (1) Nhúng/kết nối **Lead Form WordPress** tạo `crm.lead` + UTM, và (2) **Hứng đơn hàng từ WooCommerce** tạo/cập nhật `res.partner` + `crm.lead` (hoặc `sale.order` nháp).

### `TASK 7` — Đề xuất Khác biệt (`A4.10`)
- Xuất `output_baocao/A4-10 - GoiyQuaBieuTramHuongNguHanh - Nhóm 06.docx` theo **khung 4 chương sắc gọn**:
  1. `CHƯƠNG 1. THỰC TRẠNG VÀ HƯỚNG TIẾP CẬN`: nêu rõ điểm nghẽn tư vấn trầm phong thủy ("Liên hệ"), tỷ lệ Lead thất bại và hướng cá nhân hóa trải nghiệm mua quà.
  2. `CHƯƠNG 2. GIẢI PHÁP 1 – CÔNG CỤ GỢI Ý QUÀ BIẾU TRẦM HƯƠNG THEO NGŨ HÀNH & NGÂN SÁCH`: luồng `Vấn đề → Giải pháp → Cơ chế 1-2-3-4 → Ảnh chạy live demo thật` tại `/tu-van-qua-tram` nối thẳng `crm.lead`.
  3. `CHƯƠNG 3. GIẢI PHÁP 2 – TỰ ĐỘNG PHÂN LOẠI & NUÔI DƯỠNG LOST LEADS`: dùng Odoo 18 `Automation Rules` tự gắn tag và tạo Activity chăm sóc lại theo từng `Lost Reason`.
  4. `CHƯƠNG 4. GIẢI PHÁP 3 – CẢNH BÁO CƠ HỘI NGUỘI & TỰ ĐỘNG PHÂN HẠNG VIP`: quy tắc cảnh báo cơ hội quá hạn tương tác + tự gắn tag VIP theo ngưỡng giá trị/tần suất mua.

---

## Trục 4 — Cổng Kiểm Chứng Dùng Chung (Verification Gate)

- Mọi `.docx` mới hoặc cập nhật đều phải đi qua kiểm tra XML tự động (`verify_task1.py` / script riêng từng tài liệu):
  - `Times New Roman` 100%, `0` trang trắng khi Word render (`w:updateFields w:val="true"`), `0` màu brochure (`#5C3A21`, `#C59B43`, `#FAF6F2`).
  - `Zero-Leak + AI Cliché Check` = `0` lỗi trên toàn bộ `word/*.xml`.
  - Mọi ảnh `>= 1440x900`, `> 10KB`, đã dùng `Pillow` che kín `API Key`, `App Password`, `Webhook Token` và mật khẩu.
  - Mọi bản ghi test phát sinh từ `TASK 5+` mang tiền tố `[TEST-AGENT]` và được xóa sạch ngay sau khi chụp ảnh.
