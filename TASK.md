# MASTER TASK SPEC – ĐỒ ÁN CRM ODOO 18 COMMUNITY (NHÓM 06)

## 0. THÔNG TIN CỐ ĐỊNH & NGUỒN SỰ THẬT (SINGLE SOURCE OF TRUTH)
- **Đơn vị:** Trường ĐH Công nghệ Thông tin – ĐHQG TP.HCM (UIT) | Khoa Hệ thống Thông tin
- **Môn học / Lớp:** Quản trị Quan hệ Khách hàng và Nhà cung cấp (CRM) – Lớp `EC213.R12`
- **GVHD:** ThS. Văn Đức Sơn Hà | **Nhóm:** Nhóm 06 (4 thành viên) | **Năm:** 2026
- **Doanh nghiệp:** Cơ sở kinh doanh **Trầm Hương Thanh Hằng**
- **Hệ thống thực tế:** Odoo 18 Community (LGPL-3, Docker + PostgreSQL 16) | URL: `https://odoo.tramhuongthanhhang.me` | DB: `crm_thanhhang`
- **Tài liệu nguồn bắt buộc đọc:**
  - `context_va_yeu_cau/BoiCanh_Va_TienDo_CRM_ThanhHang.docx`
  - `context_va_yeu_cau/TieuChi_DoAn_CRM_A4.docx`
  - `context_va_yeu_cau/DANHSACHTHANHVIEN.txt`
  - `context_va_yeu_cau/Template-5(1).docx`
- **Thông tin kết nối:** Đọc từ `.env` ở thư mục gốc (`ODOO_URL`, `ODOO_DB`, `ODOO_ADMIN_EMAIL`, `ODOO_ADMIN_PASSWORD`, `ODOO_API_KEY`).

---

## 1. LUẬT BẤT DI BẤT DỊCH (GLOBAL GUARDRAILS – VI PHẠM = FAIL)
1. **3 Ràng buộc nghiệp vụ Trầm Hương Thanh Hằng:**
   - Mô hình **thương mại thuần túy** 7 nhóm sản phẩm trầm hương & gỗ quý. **TUYỆT ĐỐI KHÔNG** nhắc tới Sản xuất (`Odoo Manufacturing`, MRP, BOM) hoặc gia công xâu chuỗi.
   - **TUYỆT ĐỐI KHÔNG** đưa nghiệp vụ đặt cọc khách hàng vào quy trình bán hàng.
   - Mọi mức giá bán, giá vốn, chi phí đều phải ghi chú là **giá giả định mô phỏng phục vụ đồ án** (do website thực tế để "Liên hệ").
2. **Chống nhiễm dữ liệu mẫu (`ANTI-CONTAMINATION`):**
   - Thư mục `context_va_yeu_cau/đồ án tham khảo/` là của Nhóm 3 (Trung tâm IELTS).
   - **CẤM** quét toàn bộ thư mục tham khảo cùng lúc; làm Task nào CHỈ mở đúng 1 file mẫu chỉ định của Task đó để học format & bố cục.
   - **ZERO-LEAK CHECK:** Trước khi kết thúc bất kỳ file `.docx` nào, bắt buộc chạy script grep/python kiểm tra = 0 kết quả cho các từ cấm: `IELTS`, `Nhóm 3`, `Nhom3`, `Hoàng Phương Nhật Nam`, `signatureofyouth`, `Manufacturing`, `EC213.Q12`, `Outlook`, `Entra`.
3. **Bảo vệ dữ liệu thật trên Odoo (`crm_thanhhang`):**
   - Trong **Task 1, 2, 3**: chế độ **STRICT READ-ONLY** (cấm gọi `create`, `write`, `unlink`; cấm sửa/xóa 36 SKU `SP-...`, 18 KH `KH-001`–`KH-018`, 21 cơ hội `[CH-001]`–`[CH-021]`).
   - Từ **Task 5 trở đi** (khi test API/Webhook/Module): mọi bản ghi thử nghiệm bắt buộc có tiền tố `[TEST-AGENT]` và dọn sạch sau khi chụp minh chứng.
4. **Chuẩn trình bày Word học thuật UIT (giống `Report-Nhom3.docx`):**
   - Khổ A4, lề Trái 3.0cm / Phải 2.0cm / Trên-Dưới 2.5cm, font **Times New Roman** (nội dung 13pt, chữ đen nền trắng sạch, giãn dòng 1.3, căn đều Justify). KHÔNG dùng banner màu nâu kiểu brochure.
   - Section 1 (Trang bìa, Lời mở đầu, Nhận xét GV, Mục lục, Danh mục hình ảnh): không đánh số trang. Section 2 (từ `CHƯƠNG 1.`): đánh số `1, 2, 3...` căn giữa footer.
   - Dùng trường TOC thật của Word (`TOC \o "1-4" \h \z \u`) và Table of Figures (`TOC \h \z \c "Hình"`) kèm `w:updateFields w:val="true"`. Mọi ảnh có caption căn giữa in nghiêng dạng `Hình X.Y. Tên hình`.
5. **Chất lượng ảnh & Bảo mật:**
   - Browser Agent độ phân giải `>= 1440x900`, bắt buộc chờ hết chữ `Loading` mới chụp.
   - Bắt buộc dùng `Pillow` che kín mật khẩu, Gmail App Password, API Key thật trên ảnh; tuyệt đối không ghi key thật vào code, báo cáo hay file `.zip` nộp bài.
6. **Chuẩn Văn Phong & Kỹ năng Quy chuẩn (`Style Guide` — Mục 1.6):**
   - **Bắt buộc đọc `.agent/skills/uit-crm-style/SKILL.md`** trước khi soạn thảo, rà soát hoặc chụp ảnh minh chứng cho bất kỳ chương báo cáo hay tài liệu bổ sung nào từ `TASK 4 → TASK 8`.
   - **Ngắn gọn, trực diện (câu 15–25 chữ):** Mỗi mục mở đầu 1–2 câu khái niệm ngắn → `Bước 1`, `Bước 2`... → từ 3 trường trở lên tách gạch đầu dòng `Tên trường: Giải thích 1 dòng` → chèn ảnh `Hình X.Y.`. Tài liệu Module & A4.10 viết theo mạch `Vấn đề / Câu hỏi quản trị → Giải pháp → Cơ chế 1-2-3-4 / Trường dữ liệu → Ảnh kết quả`. Tuyệt đối không sao chép lỗi đánh số (`Hình ..`, nhầm `Heading 3`) của tài liệu mẫu.
   - **Loại bỏ văn phong "mùi AI" & không lặp ý:** Cấm các cụm từ *"vận hành trơn tru"*, *"đồng bộ tuyệt đối"*, *"phân tách rạch ròi"*, *"khác biệt hóa"*, *"mang tính chiến lược"*, *"phương pháp tiếp cận toàn diện"*, *"tối ưu hóa sâu"*. Các ràng buộc phạm vi & ghi chú *"giá giả định mô phỏng"* đặt đúng chỗ, không lặp lại máy móc.

---

## 2. LỘ TRÌNH THỰC THI THEO TỪNG TIÊU CHÍ (CHẠY CUỐN CHIẾU)

### [x] TASK 1 — Khung Báo cáo chính + CHƯƠNG 1: Tổng quan đề tài (Tiêu chí A4.1)
- **File mẫu duy nhất được đọc:** `context_va_yeu_cau/đồ án tham khảo/Report-Nhom3.docx` (chỉ đọc phần đầu sách + Chương 1).
- **Đầu ra:**
  - `output_baocao/scripts/build_report.py` (kiến trúc tách module theo từng chương: `ch1_overview.py`, `ch2_setup.py`, ...).
  - `output_baocao/Report-Nhom06.docx` (hoàn thiện: Trang bìa UIT Nhóm 06, Lời mở đầu, Nhận xét GV, Mục lục, Danh mục hình ảnh, và Chương 1 mục `1.1 → 1.4` — mục `1.4.1` chỉ giới thiệu 5 phân hệ: CRM, Sales, Invoicing, Contacts, Employees).
- **Cổng nghiệm thu (Verification Gate):**
  - [x] File `.docx` mở không lỗi XML, font 100% Times New Roman.
  - [x] Đủ 5 phần đầu sách + Chương 1 có Section Break tách đánh số trang từ trang 1 của Chương 1.
  - [x] Script kiểm tra Zero-Leak = 0 từ cấm; không nhắc Manufacturing/BOM/đặt cọc; có ghi chú giá giả định mô phỏng.

### [x] TASK 2 — Kiểm kê Odoo (`READ-ONLY`), Chụp ảnh & Nối CHƯƠNG 2 (Tiêu chí A4.2.1 & A4.2.2)
- **File mẫu duy nhất được đọc:** `context_va_yeu_cau/đồ án tham khảo/Report-Nhom3.docx` (chỉ đọc Chương 2).
- **Chế độ Odoo:** `STRICT READ-ONLY` (KHÔNG làm lại dữ liệu).
- **Đầu ra:**
  - `output_baocao/scripts/audit_chuong2.py` + `output_baocao/chuong2_audit.json` (thống kê thật + danh sách `cleanup_warnings` cho bản ghi `[LAB-API]` còn sót hoặc `web.base.url.freeze`).
  - `output_baocao/screenshots/chuong2/` (đủ 14–16 ảnh minh chứng cho mục `2.2 → 2.11`, che kín password SMTP).
  - `output_baocao/scripts/ch2_setup.py` nối Chương 2 (`2.1 → 2.11`) vào `output_baocao/Report - Nhóm 06.docx`:
    - `2.1` Hình thức triển khai | `2.2` Cài đặt Docker Compose + Cloudflare Named Tunnel HTTPS (`https://odoo.tramhuongthanhhang.me`, trích `docker-compose.yml` thật) | `2.3` Tiền tệ VND, Múi giờ (`Asia/Ho_Chi_Minh`) & Song ngữ Anh–Việt | `2.4` 4 Users, 6 Phòng ban (4 vận hành CRM + 2 phối hợp) & Ma trận RBAC | `2.5` Avatar Admin | `2.6` Gmail SMTP (App Password) | `2.7` Sales Teams | `2.8` Leads & 5 Stages Pipeline | `2.9` Lost Reasons | `2.10` Document Layout | `2.11` Master Data & Dữ liệu giao dịch CRM (36 SKU, 18 KH, 21 Cơ hội, Báo giá, Activities).
- **Cổng nghiệm thu (Verification Gate):**
  - [x] Không có bất kỳ lời gọi `create`/`write`/`unlink` nào trong log.
  - [x] 100% số liệu trong Chương 2 khớp `chuong2_audit.json`.
  - [x] Mọi ảnh `> 10KB`, không mờ/cắt chữ, không lộ mật khẩu, đánh số `Hình 2.1.` tăng dần liên tục.
  - [x] Báo cáo lại `cleanup_warnings` cho người dùng duyệt trước khi sang Task 3.

### [x] TASK 3 — Chụp Biểu đồ & Nối CHƯƠNG 4: Báo cáo phân tích CRM/Sales (Tiêu chí A4.6)
- **Điều kiện tiên quyết:** Người dùng đã xác nhận dọn xong thẻ `[LAB-API]` (nếu có).
- **File mẫu duy nhất được đọc:** `context_va_yeu_cau/đồ án tham khảo/Report-Nhom3.docx` (phần Chương 4).
- **Chế độ Odoo:** `STRICT READ-ONLY`.
- **Đầu ra:**
  - `output_baocao/screenshots/chuong4/` (đủ 4 dạng biểu đồ: Cột, Đường, Tròn, Pivot từ `CRM -> Reporting` & `Sales -> Reporting` lọc theo Sales Team, Tháng, Nguồn UTM, Giai đoạn, Lost Reasons).
  - `output_baocao/scripts/ch4_reporting.py` nối Chương 4 (số liệu thật + phân tích nhận xét quản trị, khắc phục lỗi đánh số mục lục của file mẫu) vào `Report - Nhóm 06.docx`.
- **Cổng nghiệm thu:** Đủ 4 loại biểu đồ + ít nhất 4 chiều phân tích + có nhận xét dựa trên số liệu thật.

### [ ] TASK 4 — Quy trình CRM Nhóm BPMN (Tiêu chí A4.3.1)
- **File mẫu duy nhất được đọc:** `context_va_yeu_cau/đồ án tham khảo/QuyTrinhNhom/` (kết hợp `.agent/skills/uit-crm-style/SKILL.md` và `/humanizer`).
- **Đầu ra:** Thư mục `output_baocao/QuyTrinhNhom/` gồm:
  - `QuyTrinhTuVanBanHang-Nhom06.docx`: Bản đặc tả quy trình CRM cửa hàng Trầm Hương đúng format `QuyTrinhTuyenSinh-Nhom3.docx` (`Mục tiêu`, `Phạm vi`, `Vai trò 4 phòng ban`, `Input/Output`, `Bước 1 -> Bước 5` kèm 2 cổng quyết định XOR).
  - `QuyTrinhTuVanBanHang-Nhom06.bpmn`: Mã XML BPMN 2.0 chuẩn **Camunda Platform 7** (1 Pool, 4 Lanes: Marketing, Kinh doanh, Kế toán, CSKH; 2 Exclusive Gateways) mở trực tiếp trên Camunda Modeler Desktop.
- **Lưu ý phối hợp người dùng:** Người dùng mở `.bpmn` trên Camunda Modeler căn chỉnh nếu cần rồi xuất `.png` để hoàn tất bộ 3 file (`bpmn`, `png`, `docx`).

### [x] CHƯƠNG 3 (`A4.5` trong `Report - Nhóm 06.docx`) & [ ] TASK 5 — Module Báo cáo (`A4.9.2`)
- **File mẫu duy nhất được đọc:** `Report-Nhom3.docx` (Chương 3) + `Module-Reporting-Nhom_3.docx` (kết hợp `.agent/skills/uit-crm-style/SKILL.md`).
- **Đầu ra:**
  - `CHƯƠNG 3. QUẢN LÝ CHI PHÍ` (`3.1`–`3.3`: Chi phí, CLV, ABC) đã viết gọn theo đúng mạch `Report-Nhom3.docx` trong `output_baocao/scripts/ch3_cost_clv_abc.py`.
  - Code module báo cáo vào `addons/th_crm_abc_clv_report/`, restart Docker, cài kiểm thử trên Odoo 18 không lỗi log.
  - Xuất tài liệu riêng `output_baocao/Module-Reporting-Nhom_06.docx` mở đầu bằng **2–3 câu hỏi quản trị ngắn**, ảnh `Module Info` (`18.0.1.0.0`, `LGPL-3`), và **đủ bộ 3 ảnh `List (progressbar/badge) + Pivot + Graph` cho cả 2 góc nhìn** (Theo Phân khúc khách hàng & Theo Đội kinh doanh/Nhân viên) kèm bản in QWeb PDF.
- **Cổng nghiệm thu:** Module cài thành công trên Odoo 18, không lỗi 500/Traceback.

### [ ] TASK 6 — Module Chức năng (A4.9.1) + API & Webhook Nhóm (A4.7) + WordPress/WooCommerce (A4.8)
- **File mẫu duy nhất được đọc:** `Module-IELTSEducation-Nhom_3.docx` + `TimHieuAPIVaWebhook-Nhom3.docx` + `Report-Nhom3.docx` (Chương 5) (kết hợp `.agent/skills/uit-crm-style/SKILL.md`).
- **Đầu ra:**
  - Code module chức năng vào `addons/th_crm_social_webhook/` (lưu lịch sử tương tác MXH FB/Zalo + Chấm điểm Lead `0–100` kèm huy hiệu màu trạng thái ngay trên `crm.lead` + HTTP Controller Webhook nhận Lead Form WP & Đơn hàng WooCommerce).
  - Đóng gói `output_baocao/addons.zip` chứa cả 2 module (`th_crm_social_webhook` + `th_crm_abc_clv_report`).
  - Xuất `output_baocao/Module-TramHuongCRM-Nhom_06.docx`: chụp thẻ `Module Info`, nút/tab trên `crm.lead` kèm huy hiệu màu trạng thái, bullet từng field mới và **ảnh email nhận thật trên Gmail** (nếu có luồng gửi mail).
  - Xuất `output_baocao/TimHieuAPIVaWebhook-Nhom06.docx` (**đúng chuẩn Odoo 18 Community**): hướng dẫn khám phá Model/Field/Method qua Developer Mode (`Technical → Models`, `View Metadata`) + External API, gọi thật bằng **JSON-RPC (`/jsonrpc`) / XML-RPC (`/xmlrpc/2/`)** với `API Key`, bảng tổng hợp 4 API cá nhân không trùng Model; phần Webhook dùng `Automation Rules` (`On webhook` + `Log Calls`) + Controller endpoint, chụp đủ **4 lớp ảnh** (`Request 200 OK`, `Request lỗi 4xx/500`, `Bản ghi tạo thành công trên Odoo`, `Webhook Logs`).
  - Tích hợp WordPress + WooCommerce bắn đủ cả **Lead Form WordPress** lẫn **Đơn hàng WooCommerce** về `https://odoo.tramhuongthanhhang.me`, chụp minh chứng, dọn sạch bản ghi `[TEST-AGENT]` và nối Chương 5 vào `Report - Nhóm 06.docx`.

### [ ] TASK 7 — Đề xuất Khác biệt (Tiêu chí A4.10)
- **File mẫu duy nhất được đọc:** `context_va_yeu_cau/đồ án tham khảo/A4-10-DeXuatNhom-Nhom3.docx` (kết hợp `.agent/skills/uit-crm-style/SKILL.md`).
- **Đầu ra:** Hiện thực tính năng gợi ý Quà biếu Trầm Hương theo Ngũ Hành & Ngân sách nối thẳng `crm.lead` và xuất `output_baocao/A4-10 - GoiyQuaBieuTramHuongNguHanh - Nhóm 06.docx` theo **khung 4 chương sắc gọn**:
  - `CHƯƠNG 1.` Thực trạng & Hướng tiếp cận.
  - `CHƯƠNG 2.` Giải pháp 1 – Công cụ Gợi ý Quà biếu Trầm Hương theo Ngũ Hành & Ngân sách nối thẳng Odoo CRM (có ảnh live demo chạy thật tại `/tu-van-qua-tram`).
  - `CHƯƠNG 3.` Giải pháp 2 – Tự động phân loại & nuôi dưỡng Lost Leads theo `Lost Reason` bằng `Automation Rules`.
  - `CHƯƠNG 4.` Giải pháp 3 – Cảnh báo cơ hội nguội & Tự động phân hạng khách hàng VIP.

### [ ] TASK 8 — Hoàn thiện, Đối chiếu Checklist & Đóng gói Nộp bài
- **Việc người dùng tự gom bổ sung:** Thư mục `Cá nhân/` chứa bộ file `.bpmn`, `.png`, `.docx`, `.mp4` (quay có mặt + giọng nói trên Odoo cài máy cá nhân) của 4 thành viên.
- **Đầu ra:**
  - Xuất `output_baocao/Report-Nhom06.pdf` (sau khi cập nhật TOC & Danh mục hình ảnh).
  - Tạo `output_baocao/DanhSachThanhVien_Nhom06.docx` (phân công + tỷ lệ đóng góp).
  - Kiểm tra lần cuối tuyệt đối KHÔNG chứa `.env`, API Key thật hay file rác, đóng gói duy nhất 1 file **`Nhóm 06 - Đồ án CRM.zip`** (cấm `.rar`).

  ---

## 3. ĐẶC TẢ KỸ THUẬT CHI TIẾT CHO CÁC TASK NÂNG CAO (KHÓA CỨNG KHÔNG ĐỂ AGENT TỰ ĐOÁN)

### 3.1. Luật lắp ghép thứ tự Chương trong `output_baocao/scripts/build_report.py`
- File báo cáo chính `output_baocao/Report-Nhom06.docx` LUÔN được lắp ghép theo đúng thứ tự 5 chương giống `Report-Nhom3.docx`:
  1. `CHƯƠNG 1. TỔNG QUAN ĐỀ TÀI` (A4.1 – từ `ch1_overview.py`)
  2. `CHƯƠNG 2. CÀI ĐẶT, CẤU HÌNH VÀ NHẬP LIỆU ODOO` (A4.2 – từ `ch2_setup.py`)
  3. `CHƯƠNG 3. QUẢN LÝ CHI PHÍ, CLV VÀ ABC` (A4.5 – từ `ch3_cost_clv_abc.py`)
  4. `CHƯƠNG 4. BÁO CÁO VÀ PHÂN TÍCH DỮ LIỆU CRM` (A4.6 – từ `ch4_reporting.py`)
  5. `CHƯƠNG 5. TÍCH HỢP WORDPRESS VÀ WOOCOMMERCE` (A4.8 – từ `ch5_wordpress.py`)
- Vì `TASK 3` (Chương 4) chạy trước `TASK 5` (Chương 3), khi `ch3_cost_clv_abc.py` chưa có nội dung thì chèn trang chờ `[CHƯƠNG 3 – SẼ CẬP NHẬT Ở TASK 5]` để số thứ tự Chương và Hình (`Hình 4.1`, `Hình 4.2`...) không bao giờ bị đảo lộn.

### 3.2. Đặc tả BPMN Nhóm cho `TASK 4` (Tiêu chí A4.3.1)
- **Pool ngoài (Black-box):** `Khách hàng (Đa kênh: Web / FB / Zalo / Cửa hàng)`
- **Pool chính:** `Cơ sở kinh doanh Trầm Hương Thanh Hằng (Odoo 18 CRM)` chia đúng **3 Lanes** khớp 3 phòng ban thật:
  - Lane 1: `Bộ phận Marketing & Tiếp nhận Lead` (Tiếp nhận Lead đa kênh, lọc rác, chấm điểm, gắn UTM & chuyển Cơ hội).
  - Lane 2: `Bộ phận Kinh doanh` (Tư vấn, tạo Báo giá trực tiếp từ CRM, gửi PDF qua Gmail SMTP, đàm phán, xử lý cổng XOR: Chốt Won → Confirm Sales Order / Thất bại → Gán Lost Reason).
  - Lane 3: `Bộ phận CSKH` (Lên lịch Activities hậu mãi, chăm sóc định kỳ, Upsell khách VIP & tái kích hoạt Lost Deals).
- File `.bpmn` phải chuẩn BPMN 2.0 XML (có đủ thẻ `bpmndi:BPMNDiagram` tọa độ sạch) để mở trực tiếp trên `camunda-modeler-5.44.0-win-x64`.

### 3.3. Đặc tả Công thức ABC & CLV dùng chung cho `TASK 5` (A4.5 + Module A4.9.2)
- **Ghi chú bắt buộc:** Toàn bộ đơn giá hoạt động bên dưới là **chi phí giả định mô phỏng phục vụ đồ án**.
- **Định mức Chi phí theo hoạt động (Activity-Based Costing – ABC):**
  - `Call` (Cuộc gọi tư vấn): `35.000 VNĐ / hoạt động`
  - `Email` (Soạn báo giá & gửi mail): `20.000 VNĐ / hoạt động`
  - `Meeting` (Hẹn xem trầm trực tiếp / tiếp khách): `150.000 VNĐ / hoạt động`
  - `To-Do` (Tác vụ chuẩn bị mẫu, đóng gói, CSKH khác): `50.000 VNĐ / hoạt động`
  - Chi phí tiếp cận đầu mối (CAC trung bình mô phỏng): Khách lẻ `80.000 VNĐ`, Khách lẻ VIP `250.000 VNĐ`, Khách sỉ / Đại lý `500.000 VNĐ`.
- **Công thức tính toán đồng nhất giữa Chương 3 và Module `th_crm_abc_clv_report`:**
  - `Tổng chi phí ABC của cơ hội/khách hàng = ∑ (Số lượng từng loại Activity × Đơn giá ABC) + CAC`
  - `Lợi nhuận gộp đơn hàng = Doanh thu bán (Sales Order đã Confirm) - Giá vốn (Cost SKU × Số lượng)`
  - `Lợi nhuận ròng CRM = Lợi nhuận gộp - Tổng chi phí ABC`
  - `CLV dự phóng (3 năm) = (Giá trị đơn trung bình × Tần suất mua/năm × Biên lợi nhuận ròng × 3 năm) - CAC` (phân tách riêng 3 phân khúc: **Khách sỉ / Đại lý**, **Khách lẻ VIP**, **Khách lẻ**).

### 3.4. Quy chuẩn Code Odoo 18 Community cho `TASK 5` & `TASK 6` (A4.9.1 & A4.9.2)
- **Điều kiện an toàn bắt buộc trước khi sửa `addons/`:** Nhắc người dùng xác nhận đã lưu bản Backup `.zip` DB `crm_thanhhang`.
- **Chuẩn cú pháp Odoo 18 (bắt buộc tuân thủ để cài không lỗi):**
  - Dùng thẻ `<list>` thay cho `<tree>` trong mọi XML view; KHÔNG dùng thuộc tính `attrs` / `states` đã bỏ (dùng `invisible="..."`, `readonly="..."` trực tiếp).
  - Đủ cấu trúc module chuẩn: `__manifest__.py` (`version: '18.0.1.0.0'`, `license: 'LGPL-3'`), `__init__.py`, `models/`, `views/`, `security/ir.model.access.csv`, `report/` (nếu có QWeb PDF).
  - Sau khi viết code xong: chạy `docker compose restart web`, kiểm tra `docker compose logs --tail=100 web` đảm bảo 0 Traceback, cài đặt module trên DB `crm_thanhhang` bằng tài khoản Admin và chụp ảnh chạy thật.
- **Module 1 – `addons/th_crm_social_webhook` (A4.9.1):**
  - Kế thừa `crm.lead`: thêm tab **Lịch sử tương tác MXH** (model `th.crm.social.log`: kênh Facebook/Zalo/Web, nội dung, thời gian, nhân viên), trường **Điểm Lead (0–100)** tự tính (`@api.depends`) theo ngân sách + phân khúc + đủ SĐT/Email, và tự phân loại **huy hiệu màu độ nóng Lead** (`Nóng` / `Ấm` / `Lạnh` hiển thị badge ngay trên Form/List `crm.lead`).
  - Mở 2 HTTP Controller endpoint JSON (có kiểm tra header bí mật `X-TH-Webhook-Token`), phối hợp cùng `Automation Rules` (`base_automation`, Trigger `On webhook` + `Log Calls`) để chụp đủ **4 lớp ảnh** (`200 OK`, `Lỗi 4xx/500`, `Bản ghi tạo thành công`, `Webhook Logs`):
    - `POST /api/th/webhook/wp-lead`: nhận Lead từ Form WordPress → tự tạo `crm.lead` kèm UTM Source.
    - `POST /api/th/webhook/woo-order`: nhận đơn hàng từ WooCommerce → tự tìm/tạo `res.partner` + tạo `crm.lead` (hoặc báo giá nháp `sale.order`).
- **Module 2 – `addons/th_crm_abc_clv_report` (A4.9.2):**
  - Tạo model báo cáo/SQL View hoặc model tính toán `th.crm.abc.clv.report` có đầy đủ chế độ xem **List (có progressbar/badge biên lợi nhuận), Pivot, Graph (Bar/Pie)** cho **cả 2 góc nhìn** (*Theo Phân khúc khách hàng* và *Theo Đội kinh doanh / Nhân viên*) kèm mẫu in **QWeb PDF**, hiển thị đúng công thức mục 3.3 từ dữ liệu thật trên Odoo (`21` cơ hội, `23` activities, `7` đơn bán).

### 3.5. Đặc tả Hạ tầng WordPress + WooCommerce (`TASK 6` – A4.8) & API Odoo 18 / API Cá nhân (`A4.7`)
- **WordPress + WooCommerce (`A4.8`):** Dựng tách biệt bằng file `docker-compose.wp.yml` (service `wordpress` cổng `8080` + `mysql:8.0`, tuyệt đối không sửa file `docker-compose.yml` của Odoo). Đăng tối thiểu 4–6 sản phẩm trầm hương chủ lực (gắn ảnh & giá giả định mô phỏng), cài plugin Form/Webhook bắn thật tới **cả 2 endpoint** `.../wp-lead` (Lead Form WordPress) và `.../woo-order` (Đơn hàng WooCommerce).
- **API Odoo 18 & API Cá nhân (`A4.7`):**
  - Phần lý thuyết nhóm trong `TimHieuAPIVaWebhook-Nhom06.docx` dùng **Developer Mode (`Technical → Models`, `View Metadata`) + External API**, xác thực `API Key` và gọi **JSON-RPC (`/jsonrpc`) / XML-RPC (`/xmlrpc/2/`)** (tuyệt đối không viết `/doc` hay `/json/2/` của Odoo 19).
  - Bảng tổng hợp 4 API cá nhân (đối chiếu 4 file trong `context_va_yeu_cau/`, không trùng Model):
    - Tài (`crm.lead`), Phúc (`sale.order`): đã hoàn thiện.
    - Khánh An (`res.partner`): ghi chú nhắc bổ sung ảnh `02. Authenticate` + `unlink` trong thư mục `Cá nhân/`.
    - Hiếu: bổ sung 1 bộ request đọc `product.template` (Postman/Python) để đảm bảo đủ 4 thành viên – 4 Model khác nhau hoàn toàn.

### 3.6. Chốt Đề xuất Khác biệt cho `TASK 7` (Tiêu chí A4.10)
- **Tài liệu đầu ra:** `output_baocao/A4-10 - GoiyQuaBieuTramHuongNguHanh - Nhóm 06.docx` (bố cục 4 chương theo `.agent/skills/uit-crm-style/SKILL.md`: Thực trạng & Hướng tiếp cận → 3 Giải pháp theo mạch `Vấn đề → Giải pháp → Cơ chế → Hiệu quả`).
- **Giải pháp 1 (Triển khai live demo thật):** **Công cụ "Gợi ý Quà biếu Trầm Hương theo Ngũ Hành (Mệnh) & Ngân sách" tích hợp trực tiếp Odoo CRM** (mở route công khai `https://odoo.tramhuongthanhhang.me/tu-van-qua-tram` ngay trong module tùy chỉnh hoặc nhúng trên WordPress).
  - **Luồng demo 30 giây:** Khách nhập Năm sinh (tự tính Mệnh Kim–Mộc–Thủy–Hỏa–Thổ) + Ngân sách (`< 1 triệu` / `1–5 triệu` / `> 5 triệu`) + Mục đích (`Đeo phong thủy` / `Thờ cúng` / `Quà biếu sếp`) → Hệ thống lọc gợi ý 2–3 SKU phù hợp từ 36 SKU thật của Trầm Hương Thanh Hằng → Khách bấm **"Nhận tư vấn mẫu này"** → Tự bắn tạo Lead trên Odoo CRM kèm ghi chú Mệnh & SKU khách chọn.
- **Giải pháp 2 & 3 (Thiết kế & Automation Rules trên Odoo 18):**
  - Giải pháp 2: Tự động phân loại và nuôi dưỡng **Lost Leads** theo `Lost Reason` bằng `Automation Rules` (gắn tag phân khúc & tạo Activity tái chăm sóc sau 30–60 ngày).
  - Giải pháp 3: Cảnh báo cơ hội quá hạn tương tác ("cơ hội nguội") và tự động gắn thẻ **Khách lẻ VIP** khi tổng giá trị hoặc tần suất mua đạt ngưỡng.

### 3.7. Cấu trúc Cây Thư mục Nộp bài Chuẩn cho `TASK 8` (`Nhóm 06 - Đồ án CRM.zip`)
Tuyệt đối nén duy nhất 01 file `.zip` (CẤM `.rar`), CẤM chứa `.env`, `Environment.json` có key thật hoặc file rác:
```text
Nhóm 06 - Đồ án CRM.zip
├── Report-Nhom06.docx
├── Report-Nhom06.pdf
├── DanhSachThanhVien_Nhom06.docx
├── TimHieuAPIVaWebhook-Nhom06.docx
├── Module-TramHuongCRM-Nhom_06.docx
├── Module-Reporting-Nhom_06.docx
├── A4-10 - GoiyQuaBieuTramHuongNguHanh - Nhóm 06.docx
├── addons.zip                                # Chứa th_crm_social_webhook/ & th_crm_abc_clv_report/
├── QuyTrinhNhom/                             # .bpmn (Camunda Desktop), .png, đặc tả .docx
└── Cá nhân/                                  # 4 thư mục thành viên (.bpmn, .png, .docx, .mp4, API)
    ├── 24521546_LaViNhanTai/
    ├── 24520499_NguyenChiHieu/
    ├── 24520038_ChuHuynhKhanhAn/
    └── 24521383_NguyTrongPhuc/